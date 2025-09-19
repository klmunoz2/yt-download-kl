"""
YouTube Audio Downloader

Una herramienta para descargar audios MP3 de YouTube.
"""

__version__ = "1.0.0"
__author__ = "KL"
__email__ = ""

from .downloader import YouTubeAudioDownloader
from .utils import validate_url, sanitize_filename

__all__ = [
    "YouTubeAudioDownloader",
    "validate_url", 
    "sanitize_filename"
]