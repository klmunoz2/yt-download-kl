# 🎵 YouTube Audio Downloader

Una herramienta completa y fácil de usar para descargar audios MP3 de YouTube con soporte para descarga individual y por lotes.

## ✨ Características Principales

- 🎵 **Descarga audio en formato MP3** de alta calidad (96-320 kbps)
- 📄 **Descarga por lotes** desde archivo de texto
- 🧹 **Limpieza automática de URLs** problemáticas
- 📊 **Barra de progreso visual** con tiempo estimado
- 🏷️ **Nombres personalizados** para cada canción
- 📋 **Resumen detallado** de todas las descargas
- 🛡️ **Manejo robusto de errores** - continúa aunque algunas fallen
- 🎯 **Soporte completo para playlists** de YouTube
- 🔄 **Conversión automática** con ffmpeg
- 💻 **Multiplataforma** (Windows, macOS, Linux)

## 🚀 Instalación Rápida

### 1. Requisitos del Sistema
- **Python 3.7+**
- **ffmpeg** (para conversión de audio)

#### Instalar ffmpeg:
```bash
# Windows (con chocolatey)
choco install ffmpeg

# macOS (con homebrew)
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt update && sudo apt install ffmpeg
```

### 2. Configurar el Proyecto
```bash
# Clonar el repositorio
git clone <repository-url>
cd yt-downloader-kl

# Crear entorno virtual (recomendado)
python -m venv env
source env/bin/activate  # Linux/macOS
# env\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

## 🎯 Uso Básico

### Descarga Individual
```bash
# Activar entorno virtual
source env/bin/activate

# Descargar una canción
python src/main.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Con nombre personalizado
python src/main.py "https://youtu.be/VIDEO_ID" --filename "Mi Canción Favorita"

# Con calidad específica
python src/main.py "URL" --quality best --output ./mi_musica
```

### 📄 Descarga por Lotes (¡Nuevo!)

#### 1. Crear archivo con URLs
Crea un archivo de texto (ej: `mis_canciones.txt`) con tus URLs:

```txt
# Mis canciones favoritas
https://www.youtube.com/watch?v=dQw4w9WgXcQ Rick Astley - Never Gonna Give You Up
https://youtu.be/9bZkp7q19f0 PSY - Gangnam Style
https://www.youtube.com/watch?v=kJQP7kiw5Fk

# También funciona con URLs complejas (se limpian automáticamente)
https://www.youtube.com/watch?v=VIDEO_ID&list=RD&start_radio=1
```

#### 2. Descargar todas las canciones
```bash
# Descargar todas las URLs del archivo
python src/main.py --file mis_canciones.txt

# Con opciones adicionales
python src/main.py --file mis_canciones.txt --quality 320 --output ./mi_coleccion
```

## 🔧 Opciones Avanzadas

### Comandos Disponibles
```bash
# Ver información sin descargar
python src/main.py --info "URL"

# Crear archivo de ejemplo
python src/main.py --create-sample ejemplo.txt

# Descargar solo video (no playlist completa)
python src/main.py "URL" --no-playlist

# Ver todas las opciones
python src/main.py --help
```

### Calidades Disponibles
- `best` - Máxima calidad (320 kbps)
- `worst` - Mínima calidad (96 kbps)
- `128`, `192`, `256`, `320` - Calidad específica en kbps

## 📋 Formato del Archivo de URLs

### Reglas Simples:
- ✅ **Una URL por línea**
- ✅ **Líneas con `#` son comentarios** (se ignoran)
- ✅ **Formato**: `URL [nombre_personalizado]`
- ✅ **URLs complejas se limpian automáticamente** 🧹

### Ejemplo Completo:
```txt
# Mi Playlist Personal
# El programa limpia automáticamente URLs problemáticas

# Canciones con nombres personalizados
https://www.youtube.com/watch?v=dQw4w9WgXcQ Rick Roll Clásico
https://youtu.be/9bZkp7q19f0 Gangnam Style

# Sin nombre personalizado (usa título original)
https://www.youtube.com/watch?v=kJQP7kiw5Fk

# URLs complejas (se limpian automáticamente)
https://www.youtube.com/watch?v=VIDEO_ID&list=RD&start_radio=1&pp=oAcB

# Playlists completas
https://www.youtube.com/playlist?list=PLAYLIST_ID
```

## 🎉 Características Destacadas

### 🧹 Limpieza Automática de URLs
El programa **automáticamente detecta y limpia** URLs problemáticas:
- ❌ URLs con `start_radio=1` (YouTube Radio)
- ❌ URLs con `list=RD` (Playlists automáticas)
- ❌ Parámetros complejos que causan errores
- ✅ **Se convierten automáticamente** a URLs simples y funcionales

### 📊 Progreso Detallado
Durante la descarga verás:
- 📥 Nombre del archivo que se está descargando
- 📊 Barra de progreso visual (40 caracteres)
- ⚡ Velocidad de descarga en tiempo real
- ⏱️ Tiempo estimado restante (ETA)
- 🔄 Progreso de conversión a MP3

### 📈 Resumen Final
Al completar las descargas obtienes:
- ✅ Número de descargas exitosas
- ❌ Número de descargas fallidas
- 📁 Lista de archivos descargados
- 📂 Ubicación de los archivos

## 💡 Ejemplos Prácticos

### Álbum Completo
```txt
# Álbum: The Dark Side of the Moon
https://www.youtube.com/watch?v=URL1 01 - Speak to Me
https://www.youtube.com/watch?v=URL2 02 - Breathe
https://www.youtube.com/watch?v=URL3 03 - On the Run
```

### Mix de Géneros
```txt
# Mi Playlist Variada
https://www.youtube.com/watch?v=URL1 Rock - Queen
https://www.youtube.com/watch?v=URL2 Pop - Michael Jackson
https://www.youtube.com/watch?v=URL3 Reggaeton - Bad Bunny
```

### URLs Complejas (se limpian automáticamente)
```txt
# Estas URLs problemáticas se arreglan solas
https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=RDdQw4w9WgXcQ&start_radio=1&pp=oAcB
https://www.youtube.com/watch?v=9bZkp7q19f0&list=RD9bZkp7q19f0&start_radio=1
```

## 🛠️ Estructura del Proyecto

```
yt-downloader-kl/
├── src/
│   ├── __init__.py          # Inicialización del paquete
│   ├── main.py              # Punto de entrada principal
│   ├── downloader.py        # Lógica de descarga y progreso
│   └── utils.py             # Utilidades y limpieza de URLs
├── downloads/               # Directorio por defecto
├── tests/                   # Tests unitarios
├── requirements.txt         # Dependencias Python
├── setup.py                # Configuración de instalación
├── LICENSE                 # Licencia MIT
└── README.md               # Esta documentación
```

## 🔍 Solución de Problemas

### ❌ Error: "ffmpeg no encontrado"
```bash
# Verificar instalación
ffmpeg -version

# Si no está instalado, seguir las instrucciones de instalación arriba
```

### ⚠️ "Algunas descargas fallaron"
- **Normal** - algunos videos pueden tener restricciones
- El proceso **continúa automáticamente** con las siguientes canciones
- Revisa el **resumen final** para ver cuáles fallaron

### 🐌 "La descarga va muy lenta"
- Verifica tu **conexión a internet**
- Algunos videos de **alta calidad** tardan más
- YouTube puede **limitar la velocidad** temporalmente

### 🚫 "Video no disponible"
- El video puede estar **privado o eliminado**
- Puede tener **restricciones geográficas**
- Verifica que la **URL sea correcta**

## 🎯 Casos de Uso

### 👤 Usuario Casual
```bash
# Descargar una canción ocasional
python src/main.py "https://youtu.be/VIDEO_ID"
```

### 🎵 Coleccionista de Música
```bash
# Descargar álbumes completos con organización
python src/main.py --file album.txt --quality best --output "./Albums/Pink Floyd"
```

### 📚 Descarga Masiva
```bash
# Procesar cientos de canciones automáticamente
python src/main.py --file mi_coleccion_completa.txt --output "./Mi Música"
```

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

## ⚖️ Disclaimer

Esta herramienta es **solo para uso educativo y personal**. Respeta los términos de servicio de YouTube y las leyes de derechos de autor de tu país. El usuario es responsable del uso que haga de esta herramienta.

---

## 🎉 ¡Disfruta tu Música!

Con YouTube Audio Downloader puedes:
- ✅ Descargar canciones individuales rápidamente
- ✅ Procesar álbumes completos automáticamente
- ✅ Organizar tu colección musical fácilmente
- ✅ Olvidarte de URLs problemáticas (se arreglan solas)

**¡Empieza ahora mismo!** 🚀