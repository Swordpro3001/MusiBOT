"""
Music queue and playback management
"""
import asyncio
import time
import random
from typing import List, Optional
from datetime import timedelta

import discord
from discord import VoiceClient

from database.models import Song, Artist
from music.getter import MusicGetter
from utils.exceptions import BotNotInVoiceException
from config import DEFAULT_STREAM_URL


class VoteSkipPoll:
    """Handles vote skip functionality"""
    
    def __init__(self, channel_members: int):
        self.votes_needed = max(2, channel_members // 2)  # At least 2 votes, or half the channel
        self.voted_users = set()
        self.created_at = time.time()
        
    def add_vote(self, user_id: int) -> bool:
        """Add a vote and return True if skip threshold is reached"""
        self.voted_users.add(user_id)
        return len(self.voted_users) >= self.votes_needed
        
    def get_progress(self) -> str:
        """Get vote progress as string"""
        return f"{len(self.voted_users)}/{self.votes_needed}"
        
    def is_expired(self, timeout: int = 30) -> bool:
        """Check if poll has expired (default 30 seconds)"""
        return time.time() - self.created_at > timeout


class MusicManager:
    """Manages music queue, playback state, and voice connection"""
    
    def __init__(self, bot):
        self.bot = bot
        self.queue: List[Song] = []
        self.current_song: Optional[Song] = None
        self.previous_song: Optional[Song] = None
        self.voice_client: Optional[VoiceClient] = None
        self.getter = MusicGetter()
        
        # Playback state
        self.song_playing_since: Optional[float] = None
        self.is_playing_flag: bool = False
        self.is_paused: bool = False
        self.pause_time: Optional[float] = None
        
        # Concurrency control
        self.play_lock = asyncio.Lock()
        
        # Vote skip
        self.active_poll_message: Optional[discord.Message] = None

    # Queue Management
    def add_to_queue(self, song: Song) -> bool:
        """Add a single song to the queue"""
        self.queue.append(song)
        return True
    
    def add_songs_to_queue(self, songs: List[Song]) -> int:
        """Add multiple songs to queue and return count"""
        for song in songs:
            self.queue.append(song)
        return len(songs)

    def remove_from_queue(self, song: Song) -> bool:
        """Remove a song from the queue"""
        if song in self.queue:
            self.queue.remove(song)
            return True
        return False

    def clear_queue(self) -> bool:
        """Clear the entire queue"""
        self.queue.clear()
        return True

    def move_to_next(self, song_index: int) -> bool:
        """Move a song from the queue to be played next"""
        if 0 <= song_index < len(self.queue):
            song = self.queue.pop(song_index)
            self.queue.insert(0, song)
            return True
        return False

    def shuffle_queue(self) -> bool:
        """Shuffle the queue"""
        if not self.queue:
            return False
        random.shuffle(self.queue)
        return True

    def next_song(self):
        """Move to the next song in queue"""
        if len(self.queue) > 0:
            self.previous_song = self.current_song
            self.current_song = self.queue.pop(0)
        else:
            self.previous_song = self.current_song
            self.current_song = None

    # Getters
    def get_queue(self) -> List[Song]:
        """Get the current queue"""
        return self.queue

    def get_current_song(self) -> Optional[Song]:
        """Get the currently playing song"""
        return self.current_song

    def get_voice_client(self) -> Optional[VoiceClient]:
        """Get the voice client"""
        return self.voice_client

    def get_queue_duration(self) -> int:
        """Get total duration of queue in seconds"""
        return sum(song.duration for song in self.queue if song.duration)

    def get_elapsed_time(self) -> int:
        """Get elapsed time of current song in seconds"""
        if not self.song_playing_since:
            return 0
        
        elapsed = int(time.time() - self.song_playing_since)
        
        # Adjust for pause time
        if self.is_paused and self.pause_time:
            elapsed -= int(time.time() - self.pause_time)
            
        return max(0, elapsed)

    # State Checks
    def is_playing(self) -> bool:
        """Check if currently playing music"""
        return (self.voice_client and 
                self.voice_client.channel and 
                self.voice_client.source and 
                self.current_song is not None)

    def is_connected(self) -> bool:
        """Check if connected to a voice channel"""
        return self.voice_client and self.voice_client.is_connected()

    # Voice Connection Management
    async def connect_to_channel(self, channel: discord.VoiceChannel) -> bool:
        """Connect to a voice channel"""
        if not self.voice_client:
            self.voice_client = await channel.connect()
            return True
        else:
            if self.voice_client.channel != channel:
                if len(self.voice_client.channel.members) == 1:
                    await self.voice_client.move_to(channel)
                    return True
                else:
                    from utils.exceptions import DifferentVoiceChannelException
                    raise DifferentVoiceChannelException("Ich bin bereits in einem anderen Channel")
            else:
                return True

    async def disconnect(self) -> bool:
        """Disconnect from voice channel"""
        if self.voice_client and self.voice_client.is_connected():
            await self.voice_client.disconnect()
            self.voice_client = None
            self.queue.clear()
            self.current_song = None
            self.previous_song = None
            self.is_paused = False
            self.active_poll_message = None
            return True
        else:
            raise BotNotInVoiceException()

    # Playback Control
    def pause_resume(self) -> tuple[bool, str]:
        """Toggle pause/resume state"""
        if not self.voice_client or not self.is_playing():
            return False, "Ich spiele gerade nichts"

        if self.voice_client.is_paused():
            self.voice_client.resume()
            self.is_paused = False
            # Adjust the playing time to account for pause duration
            if self.pause_time and self.song_playing_since:
                pause_duration = time.time() - self.pause_time
                self.song_playing_since += pause_duration
            self.pause_time = None
            return True, "▶️ Song fortgesetzt"
        else:
            self.voice_client.pause()
            self.is_paused = True
            self.pause_time = time.time()
            return True, "⏸️ Song pausiert"

    def skip(self) -> bool:
        """Skip the current song"""
        if self.voice_client and self.is_playing():
            self.voice_client.stop()
            return True
        return False

    async def play_previous(self) -> Optional[Song]:
        """Play the previous song again"""
        if not self.previous_song:
            return None

        # Add previous song to front of queue
        self.queue.insert(0, self.previous_song)
        
        if self.is_playing():
            self.voice_client.stop()
        else:
            await self.play_next()
            
        return self.previous_song

    def stop_playback(self):
        """Stop playback and clear queue"""
        if self.voice_client and self.is_playing():
            self.current_song = None
            self.queue.clear()
            self.voice_client.stop()

    # Status Management
    async def set_status(self):
        """Update bot status with current song"""
        try:
            if self.current_song:
                activity = discord.Game(name=self.current_song.name)
            else:
                activity = discord.Game(name="Nix")
            await self.bot.change_presence(activity=activity)
        except Exception as e:
            print(f"Error setting status: {e}")

    # Dummy Song Management (for streams)
    async def set_dummy_song(self, url: str = DEFAULT_STREAM_URL):
        """Set or update the dummy song in the database"""
        try:
            dummy_song = self.getter.db.get_dummy(Song)
            if dummy_song:
                dummy_song.url = url
                dummy_song.stream_url = url
                dummy_song.name = "OE3 Live Stream"
                self.getter.db.update(Song, dummy_song)
            else:
                dummy_song = Song(
                    name="OE3 Live Stream",
                    url=url,
                    stream_url=url,
                    duration=0,
                    artists=self.getter.db.get_or_add_by_name(Artist, "OE3"),
                    platforms=self.getter.yt
                )
                self.getter.db.add(Song, dummy_song)
            
            print(f"Dummy song set to: {url}")
        except Exception as e:
            print(f"Error setting dummy song: {e}")

    # Playback Engine
    async def play_next(self, error=None):
        """Play the next song in queue"""
        async with self.play_lock:
            self._reset_playback_state()
            
            if error:
                print(f"Error playing song: {error}")

            if not self.voice_client or not self.voice_client.is_connected():
                print("Voice client not connected, stopping playback")
                return

            self.next_song()
            if self.current_song is None:
                print("Queue empty – nothing more to play")
                await self.set_status()
                try:
                    await self.voice_client.disconnect()
                except Exception as e:
                    print(f"Error disconnecting from voice channel: {e}")
                return

            print(f"Playing: {self.current_song.name}")
            
            # Try to play with retries
            for attempt in range(3):
                try:
                    success = await self._attempt_play()
                    if success:
                        return
                except Exception as e:
                    print(f"Error in play attempt {attempt + 1}: {e}")
                    if attempt == 2:  # Last attempt
                        print("All play attempts failed, trying next song")
                        if self.queue:
                            asyncio.create_task(self.play_next())
                        return
                    
                    await asyncio.sleep(2)

    async def _attempt_play(self) -> bool:
        """Attempt to play current song"""
        stream_url = await self._get_valid_stream_url()
        
        if not self.voice_client.is_connected():
            print("Lost connection while preparing to play")
            return False
        
        source = discord.FFmpegPCMAudio(stream_url, **self._get_ffmpeg_options())
        
        await self.set_status()
        
        self.song_playing_since = time.time()
        self.is_playing_flag = True
        
        def after_playing(err):
            print("after_playing called")
            if err:
                print(f"Player error: {err}")
            if self.voice_client and self.voice_client.is_connected():
                asyncio.run_coroutine_threadsafe(self.play_next(), self.bot.loop)
            else:
                print("Not connected after song finished, stopping playback")
        
        self.voice_client.play(source, after=after_playing)
        return True

    async def _get_valid_stream_url(self) -> str:
        """Get a valid stream URL, refreshing if necessary"""
        import requests
        
        stream_url = self.current_song.stream_url
        
        try:
            head = requests.head(stream_url, allow_redirects=True, timeout=10)
            if head.status_code == 403 or head.status_code >= 400:
                print(f"Stream URL invalid (status {head.status_code}), reloading...")
                self.current_song = self.getter.reload_stream_url(self.current_song)
                stream_url = self.current_song.stream_url
        except requests.RequestException as e:
            print(f"Error checking stream URL, reloading: {e}")
            self.current_song = self.getter.reload_stream_url(self.current_song)
            stream_url = self.current_song.stream_url
        
        return stream_url

    def _get_ffmpeg_options(self) -> dict:
        """Get FFmpeg options for audio playback"""
        from config import FFMPEG_OPTIONS
        return FFMPEG_OPTIONS

    def _reset_playback_state(self):
        """Reset playback state variables"""
        self.song_playing_since = None
        self.is_playing_flag = False
        self.is_paused = False

    # Recovery and Reload
    def get_voice_client_on_reload(self):
        """Get existing voice client after bot reload"""
        vcs = self.bot.voice_clients
        return vcs[0] if vcs else None

    async def initialize_on_reload(self):
        """Initialize manager state after bot reload"""
        await self.set_dummy_song()
        if not self.voice_client and self.get_voice_client_on_reload():
            self.voice_client = self.get_voice_client_on_reload()
            dummy_song = self.getter.db.get_dummy(Song)
            if dummy_song:
                self.current_song = dummy_song