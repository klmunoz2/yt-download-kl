"""
Setup script para YouTube Audio Downloader
"""

from setuptools import setup, find_packages
import os

# Leer el README para la descripción larga
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Leer los requisitos
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="yt-downloader-kl",
    version="1.0.0",
    author="KL",
    author_email="",
    description="Una herramienta para descargar audios MP3 de YouTube",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/yt-downloader-kl",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio",
        "Topic :: Internet :: WWW/HTTP",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "yt-downloader=src.main:main",
        ],
    },
    keywords="youtube, audio, mp3, downloader, music",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/yt-downloader-kl/issues",
        "Source": "https://github.com/yourusername/yt-downloader-kl",
    },
)