"""
Music fetching and extraction logic
"""
import asyncio
from typing import List, Optional, Tuple, AsyncGenerator
from urllib.parse import parse_qs, urlparse
from http.client import InvalidURL

import requests
from yt_dlp import YoutubeDL

from database.database import Database
from database.models import Song, Artist, Platform
from utils.validators import URLValidator
from utils.exceptions import SongNotFound, PlaylistExtractionError
from config import YDL_OPTS, YDL_PLAYLIST_OPTS


class MusicGetter:
    """Handles fetching music from various platforms"""
    
    def __init__(self):
        self.db = Database()
        self.validator = URLValidator()
        
        # Get or create platforms
        self.yt = self.db.get_or_add_by_name(Platform, "Youtube")
        self.sc = self.db.get_or_add_by_name(Platform, "Soundcloud")

    def fetch_from_yt(self, name: str) -> Song:
        """Fetch a song from YouTube by search term"""
        try:
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info("ytsearch:" + name, download=False)
                if not info or 'entries' not in info or not info['entries']:
                    raise SongNotFound(f"No results found for: {name}")
                
                entry = info['entries'][0]
                return self._create_song_from_entry(entry, self.yt)
                
        except Exception as e:
            print(f"Error fetching from YouTube: {e}")
            raise SongNotFound(f"Could not fetch song: {name}")
        
    def fetch_from_sc(self, name: str) -> Song:
        """Fetch a song from SoundCloud by search term"""
        try:
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info("scsearch:" + name, download=False)
                if not info or 'entries' not in info or not info['entries']:
                    raise SongNotFound(f"No results found for: {name}")
                
                entry = info['entries'][0]
                return self._create_song_from_entry(entry, self.sc)
                
        except Exception as e:
            print(f"Error fetching from SoundCloud: {e}")
            raise SongNotFound(f"Could not fetch song: {name}")
        
    def fetch_from_url(self, url: str) -> Song:
        """Fetch a song from a direct URL"""
        # Check if song already exists
        existing_song = self.db.get_by_url(Song, url)
        if existing_song:
            return existing_song

        try:
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info(url, download=False)
                if info is None:
                    raise InvalidURL("Invalid URL")

                # Determine platform
                platform = self._get_platform_from_url(url)
                return self._create_song_from_entry(info, platform)
                
        except Exception as e:
            print(f"Error fetching from URL {url}: {e}")
            raise SongNotFound(f"Could not fetch song from URL: {url}")

    def fetch_playlist_from_url(self, url: str, max_songs: int = 50) -> List[Song]:
        """Fetch songs from a playlist URL (synchronous version)"""
        try:
            playlist_opts = YDL_PLAYLIST_OPTS.copy()
            playlist_opts.update({
                'playlistend': max_songs,
                'playliststart': 1,
            })

            print(f"Attempting to extract playlist from: {url}")
            
            with YoutubeDL(playlist_opts) as ydl:
                playlist_info = self._extract_playlist_info(ydl, url)
                entries = self._get_playlist_entries(playlist_info, url, ydl)
                
                if not entries:
                    raise PlaylistExtractionError("No playlist entries found")

                return self._process_playlist_entries(entries, url, max_songs)

        except Exception as e:
            print(f"Error fetching playlist from URL {url}: {e}")
            raise PlaylistExtractionError(f"Playlist extraction failed: {str(e)}")
        
    async def fetch_and_stream_playlist(self, url: str, max_songs: int = 50) -> AsyncGenerator[
        Tuple[Optional[Song], List[Song], int], None]:
        """Improved playlist fetching with streaming results"""
        try:
            print(f"[stream] Starting playlist extraction from: {url}")
            
            # Extract playlist ID from URL
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            
            if 'list' not in query_params:
                raise PlaylistExtractionError("No playlist ID found in URL")
                
            playlist_id = query_params['list'][0]
            playlist_url = f"https://www.youtube.com/playlist?list={playlist_id}"
            
            playlist_opts = YDL_PLAYLIST_OPTS.copy()
            playlist_opts.update({
                'playlistend': max_songs,
                'playliststart': 1,
            })

            with YoutubeDL(playlist_opts) as ydl:
                playlist_info = self._extract_playlist_info(ydl, playlist_url)
                entries = self._get_playlist_entries(playlist_info, playlist_url, ydl)
                
                if not entries:
                    raise PlaylistExtractionError("Playlist appears to be empty or private")

                # Process entries and yield results
                processed_songs = []
                
                for i, entry in enumerate(entries[:max_songs]):
                    try:
                        song = await self._process_single_playlist_entry(entry, i)
                        if song:
                            processed_songs.append(song)
                            
                            # Yield first song immediately
                            if i == 0:
                                yield song, processed_songs, len(entries)
                    except Exception as e:
                        print(f"[stream] Error processing entry {i+1}: {e}")
                        continue

                # Final yield with all processed songs
                yield None, processed_songs, len(entries)

        except Exception as e:
            print(f"[stream] Fatal error in playlist fetching: {e}")
            raise PlaylistExtractionError(f"Playlist extraction failed: {str(e)}")

    def get_song_by_name(self, name: str) -> Song:
        """Get song by name, fetch from YouTube if not in database"""
        db_song = self.db.get_by_name(Song, name)
        if db_song:
            return db_song
        else:
            return self.fetch_from_yt(name)

    def get_song_by_url(self, url: str) -> Song:
        """Get song by URL, fetch if not in database"""
        db_song = self.db.get_by_url(Song, url)
        if db_song:
            return db_song
        else:
            return self.fetch_from_url(url)

    def _create_song_from_entry(self, entry: dict, platform: Platform) -> Song:
        """Create a Song object from yt-dlp entry"""
        try:
            # Extract basic info
            title = entry.get('title', 'Unknown Title')
            duration = entry.get('duration', 0)
            url = entry.get('webpage_url', '')
            
            # Extract artist info
            artist_name = entry.get('uploader', 'Unknown Artist')
            artist = self.db.get_or_add_by_name(Artist, artist_name)
            
            # Create song object
            song = Song(
                name=title,
                artist=artist.name,
                platform=platform.id,
                url=url,
                duration=duration,
                stream_url=url  # Will be updated when needed
            )
            
            # Save to database
            self.db.add(Song, song)
            return song
            
        except Exception as e:
            print(f"Error creating song from entry: {e}")
            raise SongNotFound("Failed to create song object")

    def _get_platform_from_url(self, url: str) -> Platform:
        """Determine platform from URL"""
        if 'youtube.com' in url or 'youtu.be' in url:
            return self.yt
        elif 'soundcloud.com' in url:
            return self.sc
        else:
            return self.yt  # Default to YouTube

    def _extract_playlist_info(self, ydl: YoutubeDL, url: str) -> dict:
        """Extract playlist information"""
        try:
            info = ydl.extract_info(url, download=False)
            if not info:
                raise PlaylistExtractionError("Could not extract playlist info")
            return info
        except Exception as e:
            print(f"Error extracting playlist info: {e}")
            raise PlaylistExtractionError(f"Playlist extraction failed: {str(e)}")

    def _get_playlist_entries(self, playlist_info: dict, url: str, ydl: YoutubeDL) -> List[dict]:
        """Get playlist entries from playlist info"""
        try:
            if 'entries' not in playlist_info:
                raise PlaylistExtractionError("No entries found in playlist")
            
            entries = playlist_info['entries']
            if not entries:
                raise PlaylistExtractionError("Playlist is empty")
            
            return entries
            
        except Exception as e:
            print(f"Error getting playlist entries: {e}")
            raise PlaylistExtractionError(f"Failed to get playlist entries: {str(e)}")

    def _process_playlist_entries(self, entries: List[dict], url: str, max_songs: int) -> List[Song]:
        """Process playlist entries into Song objects"""
        songs = []
        
        for i, entry in enumerate(entries[:max_songs]):
            try:
                if entry:
                    platform = self._get_platform_from_url(url)
                    song = self._create_song_from_entry(entry, platform)
                    songs.append(song)
            except Exception as e:
                print(f"Error processing playlist entry {i+1}: {e}")
                continue
        
        return songs

    async def _process_single_playlist_entry(self, entry: dict, index: int) -> Optional[Song]:
        """Process a single playlist entry asynchronously"""
        try:
            if not entry:
                return None
                
            platform = self._get_platform_from_url(entry.get('webpage_url', ''))
            if platform:
                song = self._create_song_from_entry(entry, platform)
                return song
            return None
            
        except Exception as e:
            print(f"Error processing playlist entry {index+1}: {e}")
            return None

    def reload_stream_url(self, song: Song) -> bool:
        """Reload stream URL for a song"""
        try:
            if not song.url:
                return False
                
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info(song.url, download=False)
                if info and 'url' in info:
                    song.stream_url = info['url']
                    self.db.update(Song, song)
                    return True
                    
        except Exception as e:
            print(f"Error reloading stream URL: {e}")
            
        return False

    def validate_stream_url(self, url: str) -> bool:
        """Validate if a stream URL is still accessible"""
        try:
            response = requests.head(url, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Error validating stream URL: {e}")
            return False