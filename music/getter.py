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