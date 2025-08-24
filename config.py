"""
Configuration settings for the Discord Music Bot
"""
import datetime

# Discord Settings
OWNER_ID = 707656939869306973
COMMAND_PREFIX = "/"
CHANNEL_ID = 915698141381165066
GUILD_ID = 915698061530001448
NOTIFICATION_TIME = datetime.time(hour=23, minute=0, tzinfo=datetime.timezone.utc)

# Database Settings
DATABASE_URL = "sqlite:///musiDB.sb"
DATABASE_ECHO = True

# Music Settings
MAX_PLAYLIST_SONGS_PLAY = 100
MAX_PLAYLIST_SONGS_COMMAND = 200
QUEUE_SONGS_PER_PAGE = 15

# yt-dlp Options
YDL_OPTS = {
    'default_search': 'ytsearch',
    'format': 'bestaudio/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'outtmpl': '%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'ignoreerrors': True,
    'socket_timeout': 60,
    'retries': 3
}

YDL_PLAYLIST_OPTS = {
    'default_search': 'ytsearch',
    'format': 'bestaudio/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'outtmpl': '%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': False,
    'extract_flat': True,
    'quiet': True,
    'no_warnings': True,
    'ignoreerrors': True,
    'socket_timeout': 60,
    'retries': 3
}

# FFmpeg Options
FFMPEG_BEFORE_OPTIONS = (
    "-reconnect 1 "
    "-reconnect_streamed 1 "
    "-reconnect_at_eof 1 "
    "-reconnect_delay_max 5 "
    "-timeout 30000000 "
    "-user_agent 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36' "
    "-headers 'Accept-Language: en-US,en;q=0.9' "
    "-multiple_requests 1 "
    "-seekable 0"
)

FFMPEG_OPTIONS = {
    'options': '-vn -bufsize 4096k -maxrate 512k',
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn -use_wallclock_as_timestamps 1"
}

# Default Stream URLs
DEFAULT_STREAM_URL = "https://orf-live.ors-shoutcast.at/oe3-q2a"