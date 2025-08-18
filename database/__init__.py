# database/__init__.py
"""Database package for Discord Music Bot"""

from .database import Database
from .models import Base, Song, Artist, Platform, Playlist, Songstats

__all__ = ['Database', 'Base', 'Song', 'Artist', 'Platform', 'Playlist', 'Songstats']
