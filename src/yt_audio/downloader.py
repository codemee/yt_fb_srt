"""Core download logic using yt-dlp."""

from pathlib import Path
from typing import Optional, Dict, Any

import yt_dlp
from rich.progress import (
    Progress,
    BarColumn,
    DownloadColumn,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

from yt_audio.config import AUDIO_QUALITY, AUDIO_FORMAT, VIDEO_FORMAT


class DownloadError(Exception):
    """Custom exception for download errors."""
    pass


def download_audio(
    url: str,
    output_path: Path,
    show_progress: bool = True,
    media_type: str = "audio",
) -> tuple[str, str | None]:
    """
    Download media from supported platforms (YouTube, Facebook, etc.).

    Args:
        url: Video URL from supported platform
        output_path: Path where the file should be saved
        show_progress: Whether to show progress bar
        media_type: Type of media - "audio" (MP3) or "video" (MP4)

    Returns:
        Tuple of (primary_file_path, video_file_path)
        - For audio mode: (audio_path, video_path)
        - For video mode: (video_path, None)

    Raises:
        DownloadError: If download fails
    """
    # Determine format and post-processors based on media type
    if media_type == "video":
        file_extension = VIDEO_FORMAT
        format_spec = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        postprocessors = []
    else:  # audio
        file_extension = AUDIO_FORMAT
        format_spec = "bestaudio/best"
        postprocessors = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": AUDIO_FORMAT,
            "preferredquality": AUDIO_QUALITY,
        }]

    # Determine output template based on whether full path or directory is provided
    if output_path.is_dir() or not output_path.suffix:
        # Directory provided, let yt-dlp generate filename from video title
        outtmpl = str(output_path / "%(title)s.%(ext)s")
    else:
        # Full path provided, use it directly
        outtmpl = str(output_path.with_suffix(""))  # Remove extension, yt-dlp will add it

    # Progress tracking
    progress_bar = None
    task_id = None

    def progress_hook(d: Dict[str, Any]) -> None:
        """Hook called by yt-dlp to update progress."""
        nonlocal progress_bar, task_id

        if not show_progress:
            return

        if d["status"] == "downloading":
            if progress_bar is None:
                # Initialize progress bar on first download update
                progress_bar = Progress(
                    TextColumn("[bold blue]{task.fields[filename]}", justify="right"),
                    BarColumn(bar_width=None),
                    "[progress.percentage]{task.percentage:>3.1f}%",
                    "•",
                    DownloadColumn(),
                    "•",
                    TransferSpeedColumn(),
                    "•",
                    TimeRemainingColumn(),
                )
                progress_bar.start()

                # Get filename from download info
                filename = Path(d.get("filename", "audio.mp3")).name
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0

                task_id = progress_bar.add_task(
                    "download",
                    total=total,
                    filename=filename,
                )

            # Update progress
            if task_id is not None:
                downloaded = d.get("downloaded_bytes", 0)
                progress_bar.update(task_id, completed=downloaded)

        elif d["status"] == "finished":
            if progress_bar is not None and task_id is not None:
                progress_bar.update(task_id, completed=d.get("total_bytes", 0))
                progress_bar.stop()

    # Configure yt-dlp options
    ydl_opts = {
        "format": format_spec,
        "postprocessors": postprocessors,
        "outtmpl": outtmpl,
        "progress_hooks": [progress_hook],
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": False,
    }

    # Keep video file when extracting audio
    if media_type == "audio":
        ydl_opts["keepvideo"] = True

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info first to get the final filename
            info = ydl.extract_info(url, download=False)
            if info is None:
                raise DownloadError("Failed to extract video information")

            # Download and convert
            ydl.download([url])

            # Get the actual output filename
            final_filename = ydl.prepare_filename(info)

            # Get video extension from info
            video_ext = info.get('ext', 'mp4')

            if output_path.is_dir() or not output_path.suffix:
                # Filename was auto-generated
                # Replace original extension with appropriate format
                final_path = Path(final_filename).with_suffix(f".{file_extension}")
                video_path = Path(final_filename)
            else:
                # User specified full path
                final_path = output_path.with_suffix(f".{file_extension}")
                # Video file uses same base name but with video extension
                video_path = output_path.with_suffix(f".{video_ext}")

                # When using -o option in audio mode, yt-dlp downloads without extension
                # We need to rename the video file to include the extension
                if media_type == "audio":
                    video_path_no_ext = output_path.with_suffix("")
                    if video_path_no_ext.exists() and not video_path.exists():
                        import shutil
                        shutil.move(str(video_path_no_ext), str(video_path))

            # For audio mode, also return the video file path
            if media_type == "audio":
                return str(final_path), str(video_path)
            else:
                # Video mode only returns the video file
                return str(final_path), None

    except yt_dlp.utils.DownloadError as e:
        raise DownloadError(f"Download failed: {str(e)}")
    except Exception as e:
        raise DownloadError(f"Unexpected error: {str(e)}")
    finally:
        # Ensure progress bar is stopped
        if progress_bar is not None:
            progress_bar.stop()
