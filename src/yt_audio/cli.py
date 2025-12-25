"""Command-line interface for YouTube audio downloader."""

import sys
from pathlib import Path

import click
from rich.console import Console

from yt_audio import __version__
from yt_audio.utils import validate_url, get_output_path
from yt_audio.downloader import download_audio, DownloadError
from yt_audio.transcriber import (
    generate_subtitles,
    TranscriptionError,
    APIKeyMissingError,
    FileSizeLimitError,
)
from yt_audio.config import PLATFORM_NAMES, SUPPORTED_PLATFORMS

console = Console()


@click.command()
@click.argument("url")
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    help="Full output path including filename (e.g., 'song.mp3')",
)
@click.option(
    "--output-dir",
    "-d",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    help="Output directory (filename will be auto-generated from video title)",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    help="Suppress progress output",
)
@click.option(
    "--video",
    "-v",
    is_flag=True,
    help="Download video (MP4) instead of audio (MP3)",
)
@click.option(
    "--subtitle",
    "-s",
    is_flag=True,
    help="Generate SRT subtitles using OpenAI Whisper API (requires OPENAI_API_KEY in .env)",
)
@click.option(
    "--timestamp-granularity",
    "-g",
    type=click.Choice(["word", "segment"], case_sensitive=False),
    default="segment",
    help="Timestamp precision for subtitles (word-level or segment-level)",
)
@click.version_option(version=__version__, prog_name="yt-audio")
def main(url: str, output: str, output_dir: str, quiet: bool, video: bool, subtitle: bool, timestamp_granularity: str) -> None:
    """
    Download audio or video from YouTube and Facebook.

    URL: Video URL from supported platforms (YouTube, Facebook)

    Examples:

    \b
    # Download YouTube audio
    $ yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    \b
    # Download YouTube video
    $ yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --video

    \b
    # Download Facebook audio
    $ yt-audio "https://fb.watch/abc123"

    \b
    # Download Facebook video
    $ yt-audio "https://www.facebook.com/watch/?v=123456" -v

    \b
    # Download to specific directory
    $ yt-audio "URL" -d ~/Music

    \b
    # Download with custom filename
    $ yt-audio "URL" -o "my_song.mp3"

    \b
    # Download with subtitles
    $ yt-audio "URL" -s

    \b
    # Download with word-level timestamp subtitles
    $ yt-audio "URL" -s -g word
    """
    # Validate URL and detect platform
    is_valid, platform = validate_url(url)

    if not is_valid:
        console.print("[bold red]Error:[/bold red] Invalid or unsupported URL")
        console.print(f"\nSupported platforms: {', '.join(PLATFORM_NAMES[p] for p in SUPPORTED_PLATFORMS)}")
        console.print("\nExample URLs:")
        console.print("  YouTube: https://www.youtube.com/watch?v=VIDEO_ID")
        console.print("  Facebook: https://www.facebook.com/watch/?v=VIDEO_ID")
        sys.exit(1)

    # Resolve output path
    try:
        output_path = get_output_path(output, output_dir)
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        sys.exit(1)

    # Ensure output directory exists
    if output:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    elif output_dir:
        Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Download media
    media_type = "video" if video else "audio"
    platform_name = PLATFORM_NAMES.get(platform, platform.title())

    if not quiet:
        console.print(
            f"[bold green]Downloading {media_type} from {platform_name}:[/bold green] {url}"
        )

    try:
        final_path, video_path = download_audio(
            url,
            output_path,
            show_progress=not quiet,
            media_type=media_type,
        )

        if not quiet:
            media_desc = "Video" if video else "Audio"
            console.print(
                f"\n[bold green]Success![/bold green] {media_desc} saved to: [cyan]{final_path}[/cyan]"
            )

            # Also show video file path in audio mode
            if not video and video_path:
                console.print(
                    f"[bold green]Video file saved to:[/bold green] [cyan]{video_path}[/cyan]"
                )

        # Generate subtitles if requested
        if subtitle:
            if not quiet:
                console.print(f"\n[bold blue]Generating subtitles...[/bold blue]")

            try:
                srt_path = generate_subtitles(
                    Path(final_path),
                    timestamp_granularity=timestamp_granularity,
                    show_progress=not quiet
                )

                if not quiet:
                    console.print(
                        f"[bold green]Subtitles saved to:[/bold green] [cyan]{srt_path}[/cyan]"
                    )

            except APIKeyMissingError:
                console.print("[bold red]Error:[/bold red] OPENAI_API_KEY not found in .env file")
                console.print("Please create a .env file with: OPENAI_API_KEY=your-api-key-here")
                sys.exit(1)

            except FileSizeLimitError as e:
                console.print(f"[bold red]Error:[/bold red] {str(e)}")
                console.print("Audio file too large for Whisper API (max 25MB).")
                sys.exit(1)

            except TranscriptionError as e:
                console.print(f"[bold red]Transcription Error:[/bold red] {str(e)}")
                console.print("Subtitle generation failed, but audio file was saved.")
                sys.exit(1)

    except DownloadError as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Download cancelled by user[/bold yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]Unexpected error:[/bold red] {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
