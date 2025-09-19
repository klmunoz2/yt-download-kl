"""
Tests para el módulo utils
"""

import unittest
import sys
import os
from pathlib import Path

# Agregar el directorio padre al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import (
    validate_url,
    sanitize_filename,
    extract_video_id,
    format_size,
    format_duration,
    is_playlist_url
)


class TestUtils(unittest.TestCase):
    """Tests para las funciones de utilidad."""
    
    def test_validate_url(self):
        """Test para validación de URLs."""
        # URLs válidas
        valid_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMt9JiYIk",
            "https://m.youtube.com/watch?v=dQw4w9WgXcQ",
            "http://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "www.youtube.com/watch?v=dQw4w9WgXcQ"
        ]
        
        for url in valid_urls:
            with self.subTest(url=url):
                self.assertTrue(validate_url(url), f"URL debería ser válida: {url}")
        
        # URLs inválidas
        invalid_urls = [
            "https://www.google.com",
            "https://www.facebook.com/video",
            "not_a_url",
            "",
            "https://vimeo.com/123456"
        ]
        
        for url in invalid_urls:
            with self.subTest(url=url):
                self.assertFalse(validate_url(url), f"URL debería ser inválida: {url}")
    
    def test_sanitize_filename(self):
        """Test para sanitización de nombres de archivo."""
        test_cases = [
            ("Video: Test | File", "Video_ Test _ File"),
            ("File<>Name", "File__Name"),
            ("Normal filename", "Normal filename"),
            ("File/with\\slashes", "File_with_slashes"),
            ("File?with*special:chars", "File_with_special_chars"),
            ("   Spaces   ", "Spaces"),
            ("Multiple    spaces", "Multiple spaces")
        ]
        
        for input_name, expected in test_cases:
            with self.subTest(input_name=input_name):
                result = sanitize_filename(input_name)
                self.assertEqual(result, expected)
    
    def test_extract_video_id(self):
        """Test para extracción de ID de video."""
        test_cases = [
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("invalid_url", None)
        ]
        
        for url, expected in test_cases:
            with self.subTest(url=url):
                result = extract_video_id(url)
                self.assertEqual(result, expected)
    
    def test_format_size(self):
        """Test para formateo de tamaños."""
        test_cases = [
            (0, "0 B"),
            (1024, "1.0 KB"),
            (1048576, "1.0 MB"),
            (1073741824, "1.0 GB"),
            (500, "500.0 B"),
            (1536, "1.5 KB")
        ]
        
        for size_bytes, expected in test_cases:
            with self.subTest(size_bytes=size_bytes):
                result = format_size(size_bytes)
                self.assertEqual(result, expected)
    
    def test_format_duration(self):
        """Test para formateo de duración."""
        test_cases = [
            (0, "00:00"),
            (60, "01:00"),
            (3661, "01:01:01"),
            (125, "02:05"),
            (3600, "01:00:00")
        ]
        
        for seconds, expected in test_cases:
            with self.subTest(seconds=seconds):
                result = format_duration(seconds)
                self.assertEqual(result, expected)
    
    def test_is_playlist_url(self):
        """Test para detección de playlists."""
        playlist_urls = [
            "https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMt9JiYIk",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLrAXtmRdnEQy6nuLMt9JiYIk"
        ]
        
        for url in playlist_urls:
            with self.subTest(url=url):
                self.assertTrue(is_playlist_url(url))
        
        video_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ"
        ]
        
        for url in video_urls:
            with self.subTest(url=url):
                self.assertFalse(is_playlist_url(url))


if __name__ == "__main__":
    unittest.main()