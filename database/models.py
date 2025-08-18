"""
Database models for the Discord Music Bot
"""
from sqlalchemy import Column, String, Double, Integer, ForeignKey, TIMESTAMP, Table
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql.functions import current_timestamp

Base = declarative_base()

# Association table for many-to-many relationship between playlists and songs
songs_playlists = Table(
    "PlaylistSongs", Base.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("playlist", Integer, ForeignKey("Playlist.id")),
    Column("song", Integer, ForeignKey("Songs.id"))
)


class Artist(Base):
    """Artist model - stores information about music artists/channels"""
    __tablename__ = 'Artists'
    
    name = Column(String, unique=True, primary_key=True)
    
    # Relationships
    songs = relationship("Song", back_populates="artists")


class Platform(Base):
    """Platform model - stores information about music platforms (YouTube, SoundCloud, etc.)"""
    __tablename__ = 'Platforms'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    url = Column(String)
    
    # Relationships
    songs = relationship("Song", back_populates="platforms")


class Song(Base):
    """Song model - stores information about individual songs"""
    __tablename__ = 'Songs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    artist = Column(Integer, ForeignKey('Artists.name'))
    stream_url = Column(String)
    url = Column(String)
    duration = Column(Double)
    platform = Column(Integer, ForeignKey('Platforms.id'))
    
    # Relationships
    platforms = relationship("Platform", back_populates="songs")
    artists = relationship("Artist", back_populates="songs")
    playlist = relationship("Playlist", secondary=songs_playlists, back_populates="songs")
    songstats = relationship("Songstats", back_populates="songs", uselist=False)


class Songstats(Base):
    """Songstats model - stores playback statistics for songs"""
    __tablename__ = 'Songstats'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    song_id = Column(Integer, ForeignKey('Songs.id'))
    play_count = Column(Integer, default=0)
    last_played = Column(TIMESTAMP, default=current_timestamp)
    
    # Relationships
    songs = relationship("Song", back_populates="songstats")


class Playlist(Base):
    """Playlist model - stores user-created playlists"""
    __tablename__ = 'Playlist'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    
    # Relationships
    songs = relationship("Song", secondary=songs_playlists, back_populates="playlist")