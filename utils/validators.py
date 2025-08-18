"""
URL validation and utility functions
"""
import re
from urllib.parse import parse_qs, urlparse


class URLValidator:
    """URL validation for various music platforms"""
    
    def __init__(self):
        # YouTube URL patterns
        self.yt_re = re.compile(
            r"^((?:https?:)?\/\/)?((?:www|m)\.)?((?:youtube(?:-nocookie)?\.com|youtu.be))"
            r"(\/(?:[\w\-]+\?v=|embed\/|live\/|v\/)?)([\w\-]+)(\S+)?$"
        )
        
        # SoundCloud URL patterns
        self.sc_re = re.compile(
            r"^((?:https?:)?\/\/)?((?:www|m)\.)?((?:soundcloud\.com))"
        )
        
        # Playlist patterns
        self.yt_playlist_re = re.compile(
            r"^((?:https?:)?\/\/)?((?:www|m)\.)?((?:youtube(?:-nocookie)?\.com|youtu.be))"
            r".*[?&]list=([\w\-_]+)(&.*)?$"
        )
        self.sc_playlist_re = re.compile(
            r"^((?:https?:)?\/\/)?((?:www|m)\.)?((?:soundcloud\.com)).*\/sets\/"
        )

    def validate_yt_url(self, url: str) -> bool:
        """Check if URL is a valid YouTube URL"""
        return self.yt_re.match(url) is not None

    def validate_sc_url(self, url: str) -> bool:
        """Check if URL is a valid SoundCloud URL"""
        return self.sc_re.match(url) is not None
    
    def validate_yt_playlist_url(self, url: str) -> bool:
        """Enhanced YouTube playlist URL validation using URL parsing"""
        try:
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            
            # Check for YouTube domains
            youtube_domains = ['youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtube-nocookie.com']
            is_youtube = any(domain in parsed_url.netloc.lower() for domain in youtube_domains)
            
            # Check for youtu.be domain
            if 'youtu.be' in parsed_url.netloc.lower():
                is_youtube = True
            
            # Check for playlist parameter
            has_list = 'list' in query_params and query_params['list'][0]
            
            return is_youtube and has_list
        except Exception as e:
            print(f"Error validating YouTube playlist URL: {e}")
            return self.yt_playlist_re.match(url) is not None

    def validate_sc_playlist_url(self, url: str) -> bool:
        """Enhanced SoundCloud playlist URL validation"""
        try:
            parsed_url = urlparse(url)
            is_soundcloud = 'soundcloud.com' in parsed_url.netloc.lower()
            has_sets = '/sets/' in parsed_url.path
            return is_soundcloud and has_sets
        except Exception as e:
            print(f"Error validating SoundCloud playlist URL: {e}")
            return self.sc_playlist_re.match(url) is not None
        
    def is_playlist_url(self, url: str) -> bool:
        """Check if URL is any type of playlist"""
        return self.validate_yt_playlist_url(url) or self.validate_sc_playlist_url(url)
        
    def get_platform_from_url(self, url: str) -> str:
        """Get the platform name from URL"""
        if self.validate_yt_url(url):
            return "Youtube"
        elif self.validate_sc_url(url):
            return "Soundcloud"
        else:
            return "Unknown"


def log_to_file(message: str, filename: str = "log.json"):
    """Log message to file"""
    with open(filename, "w+") as f:
        f.write(str(message))