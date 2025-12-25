"""Subtitle generation using OpenAI Whisper API."""

import os
from pathlib import Path
from typing import Dict, Any, List

from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
from rich.console import Console

from yt_audio.config import (
    WHISPER_MODEL,
    WHISPER_MAX_FILE_SIZE,
    WHISPER_RESPONSE_FORMAT,
    SRT_MAX_CHARS_PER_LINE,
    OPENAI_API_KEY_VAR,
)

console = Console()


# Exception classes
class TranscriptionError(Exception):
    """Base exception for transcription failures."""
    pass


class APIKeyMissingError(TranscriptionError):
    """Raised when OPENAI_API_KEY is not found in .env."""
    pass


class FileSizeLimitError(TranscriptionError):
    """Raised when audio file exceeds 25MB Whisper API limit."""
    pass


class APIError(TranscriptionError):
    """Raised for OpenAI API failures."""
    pass


def load_api_key() -> str:
    """
    Load OpenAI API key from .env file.

    Searches for .env in current directory and parent directories.

    Returns:
        API key string

    Raises:
        APIKeyMissingError: If .env file or OPENAI_API_KEY not found
    """
    # Find and load .env file
    dotenv_path = find_dotenv()
    if dotenv_path:
        load_dotenv(dotenv_path)
    else:
        # Try loading from current directory
        load_dotenv()

    # Get API key from environment
    api_key = os.getenv(OPENAI_API_KEY_VAR)

    if not api_key:
        raise APIKeyMissingError(
            f"{OPENAI_API_KEY_VAR} not found in environment variables or .env file"
        )

    return api_key


def check_file_size(audio_path: Path) -> None:
    """
    Verify audio file is under 25MB (Whisper API limit).

    Args:
        audio_path: Path to audio file

    Raises:
        FileSizeLimitError: If file is too large
    """
    file_size = audio_path.stat().st_size

    if file_size > WHISPER_MAX_FILE_SIZE:
        size_mb = file_size / (1024 * 1024)
        limit_mb = WHISPER_MAX_FILE_SIZE / (1024 * 1024)
        raise FileSizeLimitError(
            f"Audio file is {size_mb:.1f}MB, exceeds Whisper API limit of {limit_mb:.0f}MB"
        )


def format_srt_timestamp(seconds: float) -> str:
    """
    Format seconds to SRT timestamp format.

    Args:
        seconds: Time in seconds (e.g., 65.234)

    Returns:
        Formatted timestamp (e.g., "00:01:05,234")
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def transcribe_audio(audio_path: Path, timestamp_granularity: str = "segment") -> Dict[str, Any]:
    """
    Transcribe audio using OpenAI Whisper API.

    Args:
        audio_path: Path to audio file (MP3)
        timestamp_granularity: "word" or "segment"

    Returns:
        Whisper API response with segments/words and timestamps

    Raises:
        APIError: If API call fails
    """
    try:
        # Load API key
        api_key = load_api_key()

        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)

        # Open and transcribe audio file
        with open(audio_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model=WHISPER_MODEL,
                file=audio_file,
                response_format=WHISPER_RESPONSE_FORMAT,
                timestamp_granularities=[timestamp_granularity]
            )

        return transcript.model_dump()

    except APIKeyMissingError:
        raise
    except Exception as e:
        raise APIError(f"Whisper API call failed: {str(e)}")


def group_words_into_segments(words: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Group words into subtitle segments (max chars per line, natural breaks).

    Args:
        words: List of word dictionaries with text, start, end

    Returns:
        List of segment dictionaries with text, start, end
    """
    segments = []
    current_text = []
    current_start = None
    current_end = None

    for word in words:
        word_text = word.get("word", "")
        word_start = word.get("start", 0)
        word_end = word.get("end", 0)

        if current_start is None:
            current_start = word_start

        # Check if adding this word would exceed line length
        test_text = " ".join(current_text + [word_text])

        if len(test_text) > SRT_MAX_CHARS_PER_LINE and current_text:
            # Save current segment
            segments.append({
                "text": " ".join(current_text),
                "start": current_start,
                "end": current_end
            })
            # Start new segment
            current_text = [word_text]
            current_start = word_start
            current_end = word_end
        else:
            current_text.append(word_text)
            current_end = word_end

    # Add final segment
    if current_text:
        segments.append({
            "text": " ".join(current_text),
            "start": current_start,
            "end": current_end
        })

    return segments


def convert_to_srt(transcription_data: Dict[str, Any], timestamp_granularity: str = "segment") -> str:
    """
    Convert Whisper API response to SRT format.

    Args:
        transcription_data: Whisper API response
        timestamp_granularity: "word" or "segment"

    Returns:
        SRT formatted string
    """
    srt_lines = []

    if timestamp_granularity == "word":
        # Get words and group them into segments
        words = transcription_data.get("words", [])
        segments = group_words_into_segments(words)
    else:
        # Use segments directly
        segments = transcription_data.get("segments", [])

    # Convert each segment to SRT format
    for index, segment in enumerate(segments, start=1):
        start_time = segment.get("start", 0)
        end_time = segment.get("end", 0)
        text = segment.get("text", "").strip()

        if not text:
            continue

        # Format timestamps
        start_ts = format_srt_timestamp(start_time)
        end_ts = format_srt_timestamp(end_time)

        # Add SRT entry
        srt_lines.append(str(index))
        srt_lines.append(f"{start_ts} --> {end_ts}")
        srt_lines.append(text)
        srt_lines.append("")  # Blank line between entries

    return "\n".join(srt_lines)


def save_srt(srt_content: str, audio_path: Path) -> Path:
    """
    Save SRT file with same name as audio file (.srt extension).

    Args:
        srt_content: SRT formatted string
        audio_path: Path to audio file

    Returns:
        Path to saved SRT file
    """
    srt_path = audio_path.with_suffix(".srt")

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_content)

    return srt_path


def generate_subtitles(
    audio_path: Path,
    timestamp_granularity: str = "segment",
    show_progress: bool = True
) -> Path:
    """
    Generate SRT subtitles from audio file using OpenAI Whisper API.

    Main orchestration function that:
    1. Loads API key
    2. Checks file size
    3. Transcribes audio
    4. Converts to SRT
    5. Saves SRT file

    Args:
        audio_path: Path to audio file
        timestamp_granularity: "word" or "segment" (default: segment)
        show_progress: Whether to show progress messages

    Returns:
        Path to saved SRT file

    Raises:
        APIKeyMissingError: If API key not found
        FileSizeLimitError: If file too large
        TranscriptionError: If transcription fails
    """
    # Check file size before API call
    check_file_size(audio_path)

    # Show progress message
    if show_progress:
        console.print("[bold cyan]Transcribing audio with Whisper API...[/bold cyan]")

    # Transcribe audio
    transcription_data = transcribe_audio(audio_path, timestamp_granularity)

    # Convert to SRT
    if show_progress:
        console.print("[bold cyan]Converting to SRT format...[/bold cyan]")

    srt_content = convert_to_srt(transcription_data, timestamp_granularity)

    # Save SRT file
    srt_path = save_srt(srt_content, audio_path)

    return srt_path
