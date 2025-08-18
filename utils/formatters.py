"""
Formatting utilities for Discord embeds and messages
"""
from datetime import timedelta
from typing import List

import discord
from discord import Embed

from database.models import Song
from config import QUEUE_SONGS_PER_PAGE


def create_queue_embed(queue: List[Song], page: int = 1, total_duration: int = 0) -> Embed:
    """Create an embed displaying the current queue"""
    page = max(1, page)
    start = (page - 1) * QUEUE_SONGS_PER_PAGE
    end = start + QUEUE_SONGS_PER_PAGE
    
    queue_text = ''
    for i, song in enumerate(queue[start:end], start=start):
        duration_str = str(timedelta(seconds=int(song.duration))) if song.duration else "Unknown"
        queue_text += f'`{i + 1}.` [**{song.name}**]({song.url}) - {duration_str}\n'
    
    total_pages = (len(queue) - 1) // QUEUE_SONGS_PER_PAGE + 1
    
    embed = Embed(
        colour=0x00FF00,
        title="Warteschlange",
        description=f'**{len(queue)} tracks**\nGesamtdauer: {timedelta(seconds=total_duration)}\n\n{queue_text}'
    )
    embed.set_footer(text=f'Seite {page} von {total_pages}')
    
    return embed


def create_now_playing_embed(song: Song, elapsed_time: int) -> Embed:
    """Create an embed showing the currently playing song"""
    duration_str = str(timedelta(seconds=int(song.duration))) if song.duration else "Unknown"
    elapsed_str = str(timedelta(seconds=elapsed_time))
    
    embed = Embed(
        title="Aktuell spielt",
        description=f"[**{song.name}**]({song.url})",
        colour=0x00FF00
    )
    embed.add_field(name="Dauer", value=duration_str, inline=True)
    embed.add_field(name="Verstrichene Zeit", value=elapsed_str, inline=True)
    
    if song.artists and song.artists.name != "Unknown":
        embed.add_field(name="Künstler", value=song.artists.name, inline=True)
    
    return embed


def create_song_added_embed(song: Song, position: int = None) -> Embed:
    """Create an embed showing a song was added to queue"""
    embed = Embed(
        title="🎵 Song hinzugefügt",
        description=f"[**{song.name}**]({song.url})",
        colour=0x00FF00
    )
    
    if song.artists and song.artists.name != "Unknown":
        embed.add_field(name="Künstler", value=song.artists.name, inline=True)
    
    if song.duration:
        duration_str = str(timedelta(seconds=int(song.duration)))
        embed.add_field(name="Dauer", value=duration_str, inline=True)
    
    if position:
        embed.add_field(name="Position in Warteschlange", value=f"#{position}", inline=True)
    
    return embed


def create_error_embed(title: str, message: str) -> Embed:
    """Create an error embed"""
    embed = Embed(
        title=f"❌ {title}",
        description=message,
        colour=0xFF0000
    )
    return embed


def create_success_embed(title: str, message: str) -> Embed:
    """Create a success embed"""
    embed = Embed(
        title=f"✅ {title}",
        description=message,
        colour=0x00FF00
    )
    return embed


def create_info_embed(title: str, message: str) -> Embed:
    """Create an info embed"""
    embed = Embed(
        title=f"ℹ️ {title}",
        description=message,
        colour=0x0099FF
    )
    return embed


def format_duration(seconds: int) -> str:
    """Format duration in seconds to human readable string"""
    if seconds <= 0:
        return "0:00"
    
    return str(timedelta(seconds=int(seconds)))


def format_song_list(songs: List[Song], start_index: int = 1, max_items: int = 10) -> str:
    """Format a list of songs as text"""
    text = ""
    for i, song in enumerate(songs[:max_items], start=start_index):
        duration = format_duration(song.duration) if song.duration else "?"
        text += f"`{i}.` {song.name[:40]}{'...' if len(song.name) > 40 else ''} ({duration})\n"
    
    if len(songs) > max_items:
        text += f"... und {len(songs) - max_items} weitere\n"
    
    return text


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate text to max length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def create_playlist_progress_embed(loaded: int, total: int, current_song: str = None) -> Embed:
    """Create an embed showing playlist loading progress"""
    progress_bar = "█" * (loaded * 10 // max(total, 1)) + "░" * (10 - (loaded * 10 // max(total, 1)))
    
    embed = Embed(
        title="🎵 Lade Playlist...",
        description=f"Progress: [{progress_bar}] {loaded}/{total}",
        colour=0x0099FF
    )
    
    if current_song:
        embed.add_field(
            name="Aktueller Song",
            value=truncate_text(current_song, 100),
            inline=False
        )
    
    return embed