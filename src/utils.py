"""
Utilidades y funciones helper para el descargador de YouTube.
"""

import re
import os
from urllib.parse import urlparse, parse_qs
from typing import Optional, List, Tuple


def validate_url(url: str) -> bool:
    """
    Valida si una URL es una URL válida de YouTube.
    
    Args:
        url (str): URL a validar
        
    Returns:
        bool: True si es una URL válida de YouTube, False en caso contrario
    """
    youtube_patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=[\w-]+',
        r'(?:https?://)?(?:www\.)?youtube\.com/playlist\?list=[\w-]+',
        r'(?:https?://)?youtu\.be/[\w-]+',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/[\w-]+',
        r'(?:https?://)?(?:m\.)?youtube\.com/watch\?v=[\w-]+'
    ]
    
    return any(re.match(pattern, url) for pattern in youtube_patterns)


def sanitize_filename(filename: str) -> str:
    """
    Limpia un nombre de archivo removiendo caracteres no válidos.
    
    Args:
        filename (str): Nombre de archivo a limpiar
        
    Returns:
        str: Nombre de archivo limpio y seguro
    """
    # Caracteres no permitidos en nombres de archivo
    invalid_chars = r'[<>:"/\\|?*]'
    
    # Reemplazar caracteres inválidos con guiones bajos
    clean_name = re.sub(invalid_chars, '_', filename)
    
    # Remover espacios múltiples y reemplazar con uno solo
    clean_name = re.sub(r'\s+', ' ', clean_name)
    
    # Remover espacios al inicio y final
    clean_name = clean_name.strip()
    
    # Limitar longitud del nombre de archivo
    if len(clean_name) > 200:
        clean_name = clean_name[:200]
    
    return clean_name


def extract_video_id(url: str) -> Optional[str]:
    """
    Extrae el ID del video de una URL de YouTube.
    
    Args:
        url (str): URL de YouTube
        
    Returns:
        Optional[str]: ID del video o None si no se puede extraer
    """
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None


def format_size(size_bytes: int) -> str:
    """
    Convierte bytes a formato legible (KB, MB, GB).
    
    Args:
        size_bytes (int): Tamaño en bytes
        
    Returns:
        str: Tamaño formateado
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def format_duration(seconds: int) -> str:
    """
    Convierte segundos a formato MM:SS o HH:MM:SS.
    
    Args:
        seconds (int): Duración en segundos
        
    Returns:
        str: Duración formateada
    """
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes:02d}:{seconds:02d}"


def ensure_directory_exists(directory: str) -> None:
    """
    Asegura que un directorio existe, creándolo si es necesario.
    
    Args:
        directory (str): Ruta del directorio
    """
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


def is_playlist_url(url: str) -> bool:
    """
    Determina si una URL es de una playlist de YouTube.
    
    Args:
        url (str): URL a verificar
        
    Returns:
        bool: True si es una playlist, False en caso contrario
    """
    return 'playlist' in url or 'list=' in url


def clean_youtube_url(url: str) -> str:
    """
    Limpia una URL de YouTube removiendo parámetros problemáticos.
    
    Args:
        url (str): URL original
        
    Returns:
        str: URL limpia
    """
    url = url.strip()
    
    # Extraer el ID del video usando patrones
    video_id_patterns = [
        r'(?:v=|/)([0-9A-Za-z_-]{11})',
        r'(?:embed/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be/)([0-9A-Za-z_-]{11})'
    ]
    
    video_id = None
    for pattern in video_id_patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            break
    
    if video_id:
        # Crear URL limpia solo con el video ID
        return f"https://www.youtube.com/watch?v={video_id}"
    
    return url


def read_urls_from_file(file_path: str) -> list:
    """
    Lee URLs desde un archivo de texto y las limpia automáticamente.
    
    Args:
        file_path (str): Ruta del archivo de texto
        
    Returns:
        list: Lista de URLs válidas y limpias
    """
    urls = []
    cleaned_count = 0
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            
        # Detectar tipo de salto de línea (Windows vs Unix)
        if '\r\n' in content:
            lines = content.split('\r\n')
        else:
            lines = content.split('\n')
            
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Ignorar líneas vacías y comentarios
            if not line or line.startswith('#'):
                continue
            
            # Limpiar la URL automáticamente
            original_url = line
            clean_url = clean_youtube_url(line)
            
            # Verificar si la URL limpia es válida
            if validate_url(clean_url):
                urls.append(clean_url)
                
                # Informar si la URL fue limpiada
                if original_url != clean_url:
                    cleaned_count += 1
                    if cleaned_count <= 3:  # Mostrar solo las primeras 3
                        print(f"🧹 Línea {line_num}: URL limpiada automáticamente")
            else:
                print(f"⚠️  Línea {line_num}: URL no válida ignorada: {line[:50]}...")
    
    except FileNotFoundError:
        print(f"❌ Error: No se pudo encontrar el archivo: {file_path}")
        return []
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return []
    
    if cleaned_count > 0:
        if cleaned_count > 3:
            print(f"🧹 ... y {cleaned_count - 3} URLs más fueron limpiadas automáticamente")
        print(f"✅ Se limpiaron automáticamente {cleaned_count} URLs problemáticas")
    
    return urls


def parse_url_line(line: str) -> tuple:
    """
    Parsea una línea que puede contener URL y nombre personalizado.
    Formato: URL [nombre_personalizado]
    
    Args:
        line (str): Línea a parsear
        
    Returns:
        tuple: (url, nombre_personalizado o None)
    """
    parts = line.strip().split(' ', 1)
    url = parts[0]
    custom_name = parts[1] if len(parts) > 1 else None
    
    return url, custom_name


def create_sample_urls_file(file_path: str) -> None:
    """
    Crea un archivo de ejemplo con URLs de muestra.
    
    Args:
        file_path (str): Ruta donde crear el archivo
    """
    sample_content = """# Archivo de URLs para YouTube Audio Downloader
# Formato: URL [nombre_personalizado]
# Las líneas que empiecen con # son comentarios y se ignoran

# Ejemplo de video individual
https://www.youtube.com/watch?v=dQw4w9WgXcQ Rick Astley - Never Gonna Give You Up

# Ejemplo de video con nombre personalizado
https://youtu.be/9bZkp7q19f0 PSY - Gangnam Style

# Ejemplo sin nombre personalizado (usará el título original)
https://www.youtube.com/watch?v=kJQP7kiw5Fk

# Ejemplo de playlist (descargará toda la playlist)
https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMt9JiYIk
"""
    
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(sample_content)
        print(f"✅ Archivo de ejemplo creado: {file_path}")
    except Exception as e:
        print(f"❌ Error al crear archivo de ejemplo: {e}")