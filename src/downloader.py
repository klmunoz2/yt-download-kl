"""
Módulo principal para descargar audios de YouTube.
"""

import os
import sys
import time
from typing import Optional, Dict, Any
from pathlib import Path

try:
    import yt_dlp
    from colorama import Fore, Style, init
    from tqdm import tqdm
except ImportError as e:
    print(f"Error: Falta una dependencia requerida: {e}")
    print("Ejecuta: pip install -r requirements.txt")
    sys.exit(1)

from .utils import (
    validate_url, 
    sanitize_filename, 
    ensure_directory_exists,
    format_size,
    format_duration,
    is_playlist_url,
    read_urls_from_file,
    parse_url_line,
    clean_youtube_url
)

# Inicializar colorama para Windows
init(autoreset=True)


class YouTubeAudioDownloader:
    """
    Clase principal para descargar audios de YouTube en formato MP3.
    """
    
    def __init__(self, output_dir: str = "downloads", quality: str = "best"):
        """
        Inicializa el descargador.
        
        Args:
            output_dir (str): Directorio donde guardar las descargas
            quality (str): Calidad del audio ('best', 'worst', o bitrate específico)
        """
        self.output_dir = Path(output_dir)
        self.quality = quality
        self.downloaded_files = []
        
        # Asegurar que el directorio de salida existe
        ensure_directory_exists(str(self.output_dir))
        
        # Configuración de yt-dlp
        self.ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'extractaudio': True,
            'audioformat': 'mp3',
            'noplaylist': False,  # Permitir playlists por defecto
            'ignoreerrors': True,  # Continuar con otros videos si uno falla
            'no_warnings': False,
            'quiet': False,
            'noprogress': False,  # Asegurar que el progreso esté habilitado
        }
    
    def _progress_hook(self, d: Dict[str, Any]) -> None:
        """
        Hook para mostrar el progreso de descarga.
        
        Args:
            d (Dict[str, Any]): Información del progreso
        """
        if d['status'] == 'downloading':
            # Extraer información del progreso
            downloaded = d.get('downloaded_bytes', 0)
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            speed = d.get('speed', 0)
            filename = d.get('filename', 'archivo')
            
            # Mostrar nombre del archivo que se está descargando
            if hasattr(self, '_current_file') and self._current_file != filename:
                print(f"\n{Fore.CYAN}📥 Descargando: {os.path.basename(filename)}{Style.RESET_ALL}")
                self._current_file = filename
            elif not hasattr(self, '_current_file'):
                print(f"\n{Fore.CYAN}📥 Descargando: {os.path.basename(filename)}{Style.RESET_ALL}")
                self._current_file = filename
            
            if total > 0:
                percentage = (downloaded / total) * 100
                speed_str = f"{format_size(speed)}/s" if speed else "N/A"
                
                # Crear barra de progreso
                bar_length = 40
                filled_length = int(bar_length * downloaded // total)
                bar = '█' * filled_length + '░' * (bar_length - filled_length)
                
                # Calcular tiempo restante
                if speed and speed > 0:
                    remaining_bytes = total - downloaded
                    eta_seconds = remaining_bytes / speed
                    eta_str = format_duration(int(eta_seconds))
                else:
                    eta_str = "N/A"
                
                print(f"\r{Fore.GREEN}[{bar}] "
                      f"{Fore.YELLOW}{percentage:.1f}% "
                      f"{Fore.BLUE}({format_size(downloaded)}/{format_size(total)}) "
                      f"{Fore.MAGENTA}{speed_str} "
                      f"{Fore.CYAN}ETA: {eta_str}{Style.RESET_ALL}", end='', flush=True)
            else:
                # Si no conocemos el tamaño total
                speed_str = f"{format_size(speed)}/s" if speed else "N/A"
                print(f"\r{Fore.CYAN}Descargando... {Fore.BLUE}{format_size(downloaded)} "
                      f"{Fore.MAGENTA}{speed_str}{Style.RESET_ALL}", end='', flush=True)
        
        elif d['status'] == 'finished':
            filename = d.get('filename', 'archivo')
            print(f"\n{Fore.GREEN}✅ Descarga completada: {os.path.basename(filename)}{Style.RESET_ALL}")
            self.downloaded_files.append(filename)
            
        elif d['status'] == 'error':
            error_msg = d.get('error', 'Error desconocido')
            print(f"\n{Fore.RED}❌ Error en descarga: {error_msg}{Style.RESET_ALL}")
            
    def _postprocessor_hook(self, d: Dict[str, Any]) -> None:
        """
        Hook para mostrar el progreso del post-procesamiento.
        
        Args:
            d (Dict[str, Any]): Información del post-procesamiento
        """
        if d['status'] == 'started':
            print(f"\n{Fore.CYAN}🔄 Iniciando conversión a MP3...{Style.RESET_ALL}")
        elif d['status'] == 'processing':
            postprocessor = d.get('postprocessor', 'Procesando')
            print(f"\r{Fore.YELLOW}⚙️  {postprocessor}...{Style.RESET_ALL}", end='', flush=True)
        elif d['status'] == 'finished':
            print(f"\n{Fore.GREEN}✅ Conversión completada{Style.RESET_ALL}")
    
    def _error_hook(self, d: Dict[str, Any]) -> None:
        """
        Hook para manejar errores durante la descarga.
        
        Args:
            d (Dict[str, Any]): Información del error
        """
        if d['status'] == 'error':
            print(f"\n{Fore.RED}✗ Error en la descarga: {d.get('error', 'Error desconocido')}{Style.RESET_ALL}")
    
    def get_video_info(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene información del video sin descargarlo.
        
        Args:
            url (str): URL del video
            
        Returns:
            Optional[Dict[str, Any]]: Información del video o None si hay error
        """
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
        except Exception as e:
            print(f"{Fore.RED}Error al obtener información del video: {e}{Style.RESET_ALL}")
            return None
    
    def download(self, url: str, custom_filename: Optional[str] = None) -> bool:
        """
        Descarga audio de YouTube.
        
        Args:
            url (str): URL del video o playlist de YouTube
            custom_filename (Optional[str]): Nombre personalizado para el archivo
            
        Returns:
            bool: True si la descarga fue exitosa, False en caso contrario
        """
        # Limpiar y validar URL automáticamente
        original_url = url
        url = clean_youtube_url(url)
        
        if original_url != url:
            print(f"{Fore.YELLOW}🧹 URL limpiada automáticamente{Style.RESET_ALL}")
            print(f"{Fore.BLUE}Original: {original_url[:60]}...{Style.RESET_ALL}")
            print(f"{Fore.GREEN}Limpia: {url}{Style.RESET_ALL}")
        
        if not validate_url(url):
            print(f"{Fore.RED}✗ URL no válida: {url}{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}🔍 Procesando URL: {url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⏳ Obteniendo información del video...{Style.RESET_ALL}")
        
        # Obtener información del video/playlist
        info = self.get_video_info(url)
        if not info:
            print(f"{Fore.RED}❌ No se pudo obtener información del video{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.GREEN}✅ Información obtenida correctamente{Style.RESET_ALL}")
        
        # Detectar si es un video individual o playlist
        is_single_video = not is_playlist_url(url) or ('entries' not in info) or (len(info.get('entries', [])) == 1)
        
        # Mostrar información
        if not is_single_video and 'entries' in info:
            print(f"{Fore.YELLOW}📋 Playlist detectada: {info.get('title', 'Sin título')}")
            print(f"{Fore.YELLOW}📊 Videos en la playlist: {len(info['entries'])}")
            
            # Preguntar si desea descargar toda la playlist
            response = input(f"{Fore.CYAN}❓ ¿Descargar toda la playlist? (s/n): {Style.RESET_ALL}").lower().strip()
            if response not in ['s', 'si', 'sí', 'y', 'yes']:
                print(f"{Fore.YELLOW}🔄 Descargando solo el video individual...{Style.RESET_ALL}")
                self.ydl_opts['noplaylist'] = True
                is_single_video = True
        
        if is_single_video:
            # Obtener información del video individual
            if 'entries' in info and info['entries']:
                video_info = info['entries'][0]
            else:
                video_info = info
                
            title = video_info.get('title', 'Sin título')
            duration = video_info.get('duration', 0)
            uploader = video_info.get('uploader', 'Desconocido')
            
            print(f"{Fore.YELLOW}🎵 Título: {title}")
            print(f"{Fore.YELLOW}👤 Canal: {uploader}")
            print(f"{Fore.YELLOW}⏱️  Duración: {format_duration(duration)}{Style.RESET_ALL}")
        
        # Configurar nombre personalizado si se proporciona
        if custom_filename:
            clean_filename = sanitize_filename(custom_filename)
            self.ydl_opts['outtmpl'] = str(self.output_dir / f'{clean_filename}.%(ext)s')
        
        # Configurar hooks de progreso
        self.ydl_opts['progress_hooks'] = [self._progress_hook]
        self.ydl_opts['postprocessor_hooks'] = [self._postprocessor_hook]
        
        try:
            # Limpiar archivos descargados previos
            self.downloaded_files.clear()
            
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                print(f"\n{Fore.CYAN}🚀 Iniciando descarga...{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}📂 Guardando en: {self.output_dir}{Style.RESET_ALL}")
                
                # Descargar
                ydl.download([url])
                
                # El post-procesamiento se maneja con el hook
                
            if self.downloaded_files:
                print(f"\n{Fore.GREEN}🎉 ¡Descarga(s) completada(s) exitosamente!{Style.RESET_ALL}")
                print(f"{Fore.CYAN}📁 Archivos guardados en: {self.output_dir}{Style.RESET_ALL}")
                
                for file in self.downloaded_files:
                    print(f"{Fore.GREEN}  ✓ {os.path.basename(file)}{Style.RESET_ALL}")
                
                return True
            else:
                print(f"{Fore.YELLOW}⚠️  No se descargaron archivos{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"\n{Fore.RED}✗ Error durante la descarga: {e}{Style.RESET_ALL}")
            return False
    
    def download_playlist(self, url: str) -> bool:
        """
        Descarga una playlist completa de YouTube.
        
        Args:
            url (str): URL de la playlist
            
        Returns:
            bool: True si la descarga fue exitosa, False en caso contrario
        """
        if not is_playlist_url(url):
            print(f"{Fore.RED}✗ La URL no parece ser una playlist{Style.RESET_ALL}")
            return False
        
        # Habilitar descarga de playlist
        self.ydl_opts['noplaylist'] = False
        return self.download(url)
    
    def set_quality(self, quality: str) -> None:
        """
        Establece la calidad del audio.
        
        Args:
            quality (str): Calidad deseada ('best', 'worst', o bitrate específico como '128')
        """
        self.quality = quality
        
        if quality == 'best':
            self.ydl_opts['postprocessors'][0]['preferredquality'] = '320'
        elif quality == 'worst':
            self.ydl_opts['postprocessors'][0]['preferredquality'] = '96'
        else:
            # Asumir que es un bitrate específico
            self.ydl_opts['postprocessors'][0]['preferredquality'] = quality
        
        print(f"{Fore.CYAN}Calidad establecida a: {quality}{Style.RESET_ALL}")
    
    def set_output_directory(self, directory: str) -> None:
        """
        Cambia el directorio de salida.
        
        Args:
            directory (str): Nuevo directorio de salida
        """
        self.output_dir = Path(directory)
        ensure_directory_exists(str(self.output_dir))
        self.ydl_opts['outtmpl'] = str(self.output_dir / '%(title)s.%(ext)s')
        
        print(f"{Fore.CYAN}Directorio de salida cambiado a: {self.output_dir}{Style.RESET_ALL}")
    
    def clear_downloaded_files(self) -> None:
        """
        Limpia la lista de archivos descargados.
        """
        self.downloaded_files.clear()
    
    def download_from_file(self, file_path: str) -> bool:
        """
        Descarga múltiples audios desde un archivo de texto con URLs.
        
        Args:
            file_path (str): Ruta del archivo con las URLs
            
        Returns:
            bool: True si todas las descargas fueron exitosas, False en caso contrario
        """
        print(f"{Fore.CYAN}📄 Leyendo URLs desde archivo: {file_path}{Style.RESET_ALL}")
        
        # Leer URLs del archivo
        urls = read_urls_from_file(file_path)
        
        if not urls:
            print(f"{Fore.RED}❌ No se encontraron URLs válidas en el archivo{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.GREEN}✅ Se encontraron {len(urls)} URLs válidas{Style.RESET_ALL}")
        
        successful_downloads = 0
        failed_downloads = 0
        
        for i, url_line in enumerate(urls, 1):
            # Parsear la línea para obtener URL y nombre personalizado
            url, custom_name = parse_url_line(url_line)
            
            print(f"\n{Fore.CYAN}{'='*60}")
            print(f"{Fore.CYAN}📥 Descarga {i}/{len(urls)}: {url}")
            if custom_name:
                print(f"{Fore.YELLOW}🏷️  Nombre personalizado: {custom_name}")
            print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
            
            try:
                # Limpiar archivos descargados previos para esta iteración
                current_downloads = len(self.downloaded_files)
                
                # Realizar descarga
                success = self.download(url, custom_name)
                
                if success:
                    successful_downloads += 1
                    print(f"{Fore.GREEN}✅ Descarga {i} completada exitosamente{Style.RESET_ALL}")
                else:
                    failed_downloads += 1
                    print(f"{Fore.RED}❌ Descarga {i} falló{Style.RESET_ALL}")
                    
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}⚠️  Descarga cancelada por el usuario")
                print(f"{Fore.CYAN}📊 Resumen hasta el momento:")
                print(f"{Fore.GREEN}  ✅ Exitosas: {successful_downloads}")
                print(f"{Fore.RED}  ❌ Fallidas: {failed_downloads}")
                print(f"{Fore.YELLOW}  ⏸️  Canceladas: {len(urls) - i + 1}{Style.RESET_ALL}")
                return False
            except Exception as e:
                failed_downloads += 1
                print(f"{Fore.RED}❌ Error en descarga {i}: {e}{Style.RESET_ALL}")
                continue
        
        # Mostrar resumen final
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}📊 RESUMEN FINAL DE DESCARGAS")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.GREEN}✅ Descargas exitosas: {successful_downloads}")
        print(f"{Fore.RED}❌ Descargas fallidas: {failed_downloads}")
        print(f"{Fore.BLUE}📁 Total de archivos descargados: {len(self.downloaded_files)}")
        print(f"{Fore.CYAN}📂 Directorio de salida: {self.output_dir}")
        
        if self.downloaded_files:
            print(f"\n{Fore.YELLOW}📋 Archivos descargados:")
            for file in self.downloaded_files:
                print(f"{Fore.GREEN}  🎵 {os.path.basename(file)}")
        
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        
        # Retornar True solo si todas las descargas fueron exitosas
        return failed_downloads == 0