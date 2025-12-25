"""Configuration constants for YouTube audio downloader."""

import os
from pathlib import Path

# Default output directory (current working directory)
DEFAULT_OUTPUT_DIR = Path.cwd()

# YouTube URL patterns for validation
YOUTUBE_URL_PATTERNS = [
    r"^(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[a-zA-Z0-9_-]{11}",
    r"^(https?://)?(www\.)?youtube\.com/watch\?.*v=[a-zA-Z0-9_-]{11}",
]

# Facebook URL patterns for validation
FACEBOOK_URL_PATTERNS = [
    r"^(https?://)?(www\.)?facebook\.com/watch/?\?v=\d+",
    r"^(https?://)?(www\.)?facebook\.com/[^/]+/videos/\d+",
    r"^(https?://)?(www\.)?fb\.watch/[a-zA-Z0-9_-]+",
    r"^(https?://)?(www\.)?facebook\.com/reel/\d+",
    r"^(https?://)?(www\.)?facebook\.com/share/v/[a-zA-Z0-9_-]+",
]

# Audio quality settings
AUDIO_QUALITY = "192"  # kbps for MP3
AUDIO_FORMAT = "mp3"

# Video format settings
VIDEO_FORMAT = "mp4"

# yt-dlp output template settings
OUTPUT_TEMPLATE = "%(title)s.%(ext)s"

# File validation
MAX_FILENAME_LENGTH = 200  # Maximum filename length (excluding extension)
INVALID_FILENAME_CHARS = r'[<>:"/\\|?*]'  # Characters to remove from filenames

# Whisper API settings
WHISPER_MODEL = "whisper-1"
WHISPER_MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB in bytes
WHISPER_RESPONSE_FORMAT = "verbose_json"
WHISPER_DEFAULT_TIMESTAMP_GRANULARITY = "segment"

# SRT formatting
SRT_MAX_CHARS_PER_LINE = 42
SRT_MAX_LINES = 2

# Platform configuration
PLATFORM_NAMES = {
    "youtube": "YouTube",
    "facebook": "Facebook",
}

SUPPORTED_PLATFORMS = ["youtube", "facebook"]

# Environment
ENV_FILE_NAME = ".env"
OPENAI_API_KEY_VAR = "OPENAI_API_KEY"
