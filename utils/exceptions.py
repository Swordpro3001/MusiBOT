"""
Custom exceptions for the Discord Music Bot
"""


class UserNotInVoiceException(Exception):
    """Raised when user is not in a voice channel"""
    def __init__(self, msg: str = "Du bist in keinem Voice Channel"):
        super().__init__(msg)


class DifferentVoiceChannelException(Exception):
    """Raised when user is in a different voice channel than the bot"""
    def __init__(self, msg: str = "Du bist in einem anderen Voice Channel"):
        super().__init__(msg)


class BotNotInVoiceException(Exception):
    """Raised when bot is not in a voice channel"""
    def __init__(self, msg: str = "Ich bin nicht in einem Voice Channel"):
        super().__init__(msg)


class PlaylistTooLargeException(Exception):
    """Raised when playlist exceeds maximum allowed size"""
    def __init__(self, msg: str = "Playlist ist zu groß (Maximum 50 Songs)"):
        super().__init__(msg)


class SongNotFound(Exception):
    """Raised when a requested song cannot be found"""
    def __init__(self, msg: str = "Song nicht gefunden"):
        super().__init__(msg)


class StreamUrlExpired(Exception):
    """Raised when a stream URL has expired"""
    def __init__(self, msg: str = "Stream URL ist abgelaufen"):
        super().__init__(msg)


class PlaylistExtractionError(Exception):
    """Raised when playlist extraction fails"""
    def __init__(self, msg: str = "Playlist konnte nicht geladen werden"):
        super().__init__(msg)