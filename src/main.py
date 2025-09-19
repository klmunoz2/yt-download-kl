#!/usr/bin/env python3
"""
YouTube Audio Downloader - Punto de entrada principal

Herramienta de línea de comandos para descargar audios MP3 de YouTube.
"""

import argparse
import sys
import os
from pathlib import Path

# Agregar el directorio padre al path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from colorama import Fore, Style, init
except ImportError:
    print("Error: colorama no está instalado. Ejecuta: pip install -r requirements.txt")
    sys.exit(1)

from src.downloader import YouTubeAudioDownloader
from src.utils import validate_url, is_playlist_url, create_sample_urls_file, clean_youtube_url

# Inicializar colorama
init(autoreset=True)


def print_banner():
    """Imprime el banner de la aplicación."""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🎵 YouTube Audio Downloader v1.0.0 🎵             ║
║                                                              ║
║              Descarga audios MP3 de YouTube                  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
    """
    print(banner)


def check_dependencies():
    """Verifica que todas las dependencias estén instaladas."""
    try:
        import yt_dlp
        import colorama
        import tqdm
    except ImportError as e:
        print(f"{Fore.RED}✗ Error: Falta una dependencia requerida: {e}")
        print(f"{Fore.YELLOW}💡 Solución: Ejecuta 'pip install -r requirements.txt'")
        return False
    
    # Verificar ffmpeg
    if os.system("ffmpeg -version > /dev/null 2>&1") != 0:
        print(f"{Fore.RED}✗ Error: ffmpeg no está instalado o no está en el PATH")
        print(f"{Fore.YELLOW}💡 Solución:")
        print(f"{Fore.YELLOW}   - Windows: choco install ffmpeg")
        print(f"{Fore.YELLOW}   - macOS: brew install ffmpeg")
        print(f"{Fore.YELLOW}   - Linux: sudo apt install ffmpeg")
        return False
    
    return True


def parse_arguments():
    """Parsea los argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Descarga audios MP3 de YouTube",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
{Fore.CYAN}Ejemplos de uso:{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s "https://www.youtube.com/watch?v=dQw4w9WgXcQ"{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s "https://youtu.be/dQw4w9WgXcQ" --output ./musica{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s "https://www.youtube.com/playlist?list=..." --quality best{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s "https://youtu.be/dQw4w9WgXcQ" --filename "Mi Canción Favorita"{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s --file urls.txt --output ./musica{Style.RESET_ALL}
  {Fore.GREEN}%(prog)s --create-sample ejemplo_urls.txt{Style.RESET_ALL}

{Fore.YELLOW}Formatos de URL soportados:{Style.RESET_ALL}
  - https://www.youtube.com/watch?v=VIDEO_ID
  - https://youtu.be/VIDEO_ID
  - https://www.youtube.com/playlist?list=PLAYLIST_ID
  - https://m.youtube.com/watch?v=VIDEO_ID

{Fore.YELLOW}Formato del archivo de URLs:{Style.RESET_ALL}
  - Una URL por línea
  - Líneas que empiecen con # son comentarios
  - Formato: URL [nombre_personalizado]
        """
    )
    
    parser.add_argument(
        "url",
        nargs='?',
        help="URL del video/playlist de YouTube o ruta del archivo con URLs"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="downloads",
        help="Directorio de salida (por defecto: downloads)"
    )
    
    parser.add_argument(
        "-q", "--quality",
        choices=["best", "worst", "128", "192", "256", "320"],
        default="192",
        help="Calidad del audio en kbps (por defecto: 192)"
    )
    
    parser.add_argument(
        "-f", "--filename",
        help="Nombre personalizado para el archivo (sin extensión)"
    )
    
    parser.add_argument(
        "--no-playlist",
        action="store_true",
        help="Descargar solo el video, no la playlist completa"
    )
    
    parser.add_argument(
        "--info",
        action="store_true",
        help="Mostrar información del video sin descargarlo"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="YouTube Audio Downloader v1.0.0"
    )
    
    parser.add_argument(
        "--file", "-F",
        help="Archivo de texto con URLs a descargar (una por línea)"
    )
    
    parser.add_argument(
        "--create-sample",
        help="Crear un archivo de ejemplo con URLs de muestra"
    )
    
    return parser.parse_args()


def show_video_info(downloader, url):
    """Muestra información del video sin descargarlo."""
    print(f"{Fore.CYAN}📋 Obteniendo información del video...{Style.RESET_ALL}")
    
    info = downloader.get_video_info(url)
    if not info:
        print(f"{Fore.RED}✗ No se pudo obtener información del video{Style.RESET_ALL}")
        return False
    
    if is_playlist_url(url) and 'entries' in info:
        print(f"\n{Fore.YELLOW}📋 INFORMACIÓN DE LA PLAYLIST:")
        print(f"   Título: {info.get('title', 'Sin título')}")
        print(f"   Videos: {len(info['entries'])}")
        print(f"   Canal: {info.get('uploader', 'Desconocido')}")
        
        print(f"\n{Fore.CYAN}🎵 VIDEOS EN LA PLAYLIST:")
        for i, entry in enumerate(info['entries'][:10], 1):  # Mostrar solo los primeros 10
            title = entry.get('title', 'Sin título') if entry else 'Video no disponible'
            duration = entry.get('duration', 0) if entry else 0
            duration_str = f"{duration//60:02d}:{duration%60:02d}" if duration else "N/A"
            print(f"   {i:2d}. {title} ({duration_str})")
        
        if len(info['entries']) > 10:
            print(f"   ... y {len(info['entries']) - 10} videos más")
    else:
        print(f"\n{Fore.YELLOW}🎵 INFORMACIÓN DEL VIDEO:")
        print(f"   Título: {info.get('title', 'Sin título')}")
        print(f"   Canal: {info.get('uploader', 'Desconocido')}")
        print(f"   Duración: {info.get('duration', 0)//60:02d}:{info.get('duration', 0)%60:02d}")
        print(f"   Vistas: {info.get('view_count', 'N/A')}")
        print(f"   Fecha de subida: {info.get('upload_date', 'N/A')}")
        print(f"   Descripción: {(info.get('description', '')[:100] + '...') if info.get('description') else 'Sin descripción'}")
    
    print(f"{Style.RESET_ALL}")
    return True


def main():
    """Función principal."""
    print_banner()
    
    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)
    
    # Parsear argumentos
    args = parse_arguments()
    
    # Crear archivo de ejemplo si se solicita
    if args.create_sample:
        create_sample_urls_file(args.create_sample)
        sys.exit(0)
    
    # Verificar que se proporcione URL o archivo
    if not args.url and not args.file:
        print(f"{Fore.RED}✗ Error: Debes proporcionar una URL o un archivo con URLs")
        print(f"{Fore.YELLOW}💡 Usa --help para ver las opciones disponibles{Style.RESET_ALL}")
        sys.exit(1)
    
    # Limpiar y validar URL si se proporciona
    if args.url:
        original_url = args.url
        args.url = clean_youtube_url(args.url)
        
        if original_url != args.url:
            print(f"{Fore.YELLOW}🧹 URL limpiada automáticamente{Style.RESET_ALL}")
            
        if not validate_url(args.url):
            print(f"{Fore.RED}✗ Error: URL no válida")
            print(f"{Fore.YELLOW}💡 Asegúrate de usar una URL válida de YouTube{Style.RESET_ALL}")
            sys.exit(1)
    
    # Crear descargador
    try:
        downloader = YouTubeAudioDownloader(
            output_dir=args.output,
            quality=args.quality
        )
        
        # Configurar calidad
        downloader.set_quality(args.quality)
        
        # Procesar archivo de URLs si se proporciona
        if args.file:
            print(f"{Fore.CYAN}📄 Modo archivo: Procesando múltiples URLs")
            print(f"{Fore.CYAN}📁 Directorio de salida: {args.output}")
            print(f"{Fore.CYAN}🎵 Calidad: {args.quality} kbps{Style.RESET_ALL}")
            
            success = downloader.download_from_file(args.file)
        else:
            # Mostrar solo información si se solicita
            if args.info:
                success = show_video_info(downloader, args.url)
                sys.exit(0 if success else 1)
            
            # Configurar para playlist o video individual
            if args.no_playlist:
                downloader.ydl_opts['noplaylist'] = True
            
            # Realizar descarga individual
            print(f"{Fore.CYAN}🎯 Iniciando descarga desde: {args.url}")
            print(f"{Fore.CYAN}📁 Directorio de salida: {args.output}")
            print(f"{Fore.CYAN}🎵 Calidad: {args.quality} kbps{Style.RESET_ALL}")
            
            success = downloader.download(args.url, args.filename)
        
        if success:
            print(f"\n{Fore.GREEN}🎉 ¡Proceso completado exitosamente!{Style.RESET_ALL}")
            sys.exit(0)
        else:
            print(f"\n{Fore.RED}❌ El proceso falló{Style.RESET_ALL}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️  Descarga cancelada por el usuario{Style.RESET_ALL}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Fore.RED}❌ Error inesperado: {e}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()