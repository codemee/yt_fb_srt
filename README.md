# yt-audio

A CLI tool to download audio and video from YouTube and Facebook.

## Features

- Download high-quality audio from YouTube and Facebook videos
- Download video files (MP4) from YouTube and Facebook
- Automatic conversion to MP3 format (192 kbps) for audio
- **Generate SRT subtitles** using OpenAI Whisper API
- Beautiful progress bar with download statistics
- Flexible output options (auto-generated or custom filenames)
- Word-level or segment-level timestamp precision
- Automatic platform detection
- Clean and intuitive command-line interface

## Supported Platforms

- **YouTube**: youtube.com, youtu.be
- **Facebook**: facebook.com/watch, fb.watch, facebook.com/reel

**Note**: Only public videos are supported. Private or login-required videos will fail with an error.

## Prerequisites

**FFmpeg is required** for audio conversion. Install it before using yt-audio:

### Windows

```bash
# Using winget
winget install ffmpeg

# Or download from https://ffmpeg.org/download.html
# Add FFmpeg to your system PATH
```

### macOS

```bash
brew install ffmpeg
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install ffmpeg
```

### Linux (Fedora)

```bash
sudo dnf install ffmpeg
```

### Verify FFmpeg installation

```bash
ffmpeg -version
```

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for Python package management.

### Install uv (if not already installed)

```bash
# macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Install yt-audio

```bash
# Clone or navigate to the project directory
cd yt_sub

# Install the package
uv pip install -e .
```

## Usage

### Basic Usage

Download audio from a YouTube video:

```bash
uv run yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

After installation with `uv pip install -e .`, you can use:

```bash
yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Options

#### Download to specific directory

```bash
yt-audio "https://youtu.be/dQw4w9WgXcQ" -d ~/Music
```

#### Custom output filename

```bash
yt-audio "https://youtu.be/dQw4w9WgXcQ" -o "my_favorite_song.mp3"
```

#### Quiet mode (suppress progress bar)

```bash
yt-audio "https://youtu.be/dQw4w9WgXcQ" --quiet
```

#### Show version

```bash
yt-audio --version
```

#### Show help

```bash
yt-audio --help
```

#### Generate subtitles

```bash
# Download audio and generate subtitles
yt-audio "https://youtu.be/dQw4w9WgXcQ" --subtitle

# Use word-level timestamps for more precise subtitles
yt-audio "https://youtu.be/dQw4w9WgXcQ" -s -g word
```

#### Download Facebook videos

```bash
# Download Facebook audio (default)
yt-audio "https://www.facebook.com/watch/?v=123456789"

# Download Facebook video (MP4)
yt-audio "https://www.facebook.com/watch/?v=123456789" --video

# Download from fb.watch short URLs
yt-audio "https://fb.watch/abc123" -v
```

#### Download YouTube videos

```bash
# Download YouTube video instead of audio
yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --video
```

### Supported URL Formats

#### YouTube
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `http://www.youtube.com/watch?v=VIDEO_ID` (auto-upgraded to HTTPS)

#### Facebook
- `https://www.facebook.com/watch/?v=VIDEO_ID`
- `https://www.facebook.com/USERNAME/videos/VIDEO_ID`
- `https://fb.watch/SHORT_CODE`
- `https://www.facebook.com/reel/VIDEO_ID`
- `https://www.facebook.com/share/v/VIDEO_ID`

## Command Reference

```
Usage: yt-audio [OPTIONS] URL

  Download audio or video from YouTube and Facebook.

Arguments:
  URL  Video URL from supported platforms (YouTube, Facebook) [required]

Options:
  -o, --output PATH                Full output path including filename
  -d, --output-dir PATH            Output directory (filename auto-generated)
  -v, --video                      Download video (MP4) instead of audio (MP3)
  -q, --quiet                     Suppress progress output
  -s, --subtitle                  Generate SRT subtitles using OpenAI Whisper API
  -g, --timestamp-granularity     Timestamp precision (word or segment, default: segment)
  --version                       Show version and exit
  --help                          Show this message and exit
```

## Examples

### Example 1: Download with auto-generated filename

```bash
$ yt-audio "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

Downloading audio from: https://www.youtube.com/watch?v=dQw4w9WgXcQ
Rick Astley - Never Gonna Give You Up.mp3 ████████████ 100.0% • 3.2 MB • 1.5 MB/s • 0:00:00

Success! Audio saved to: Rick Astley - Never Gonna Give You Up.mp3
```

### Example 2: Download to Music folder

```bash
$ yt-audio "https://youtu.be/dQw4w9WgXcQ" -d ~/Music

Downloading audio from: https://youtu.be/dQw4w9WgXcQ
Rick Astley - Never Gonna Give You Up.mp3 ████████████ 100.0% • 3.2 MB • 1.5 MB/s • 0:00:00

Success! Audio saved to: /home/user/Music/Rick Astley - Never Gonna Give You Up.mp3
```

### Example 3: Custom filename

```bash
$ yt-audio "https://youtu.be/dQw4w9WgXcQ" -o "rickroll.mp3"

Downloading audio from: https://youtu.be/dQw4w9WgXcQ
rickroll.mp3 ████████████ 100.0% • 3.2 MB • 1.5 MB/s • 0:00:00

Success! Audio saved to: rickroll.mp3
```

## Subtitle Generation

Generate SRT subtitles automatically using OpenAI's Whisper API.

### Prerequisites

1. **OpenAI API Key**: Get your API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. **API Credits**: Subtitle generation uses OpenAI's Whisper API which requires credits

### Setup

Create a `.env` file in your project directory (or current working directory):

```bash
# .env file
OPENAI_API_KEY=your-api-key-here
```

The tool will automatically search for the `.env` file in the current directory and parent directories.

### Usage

#### Basic subtitle generation (segment-level timestamps)

```bash
yt-audio "https://www.youtube.com/watch?v=VIDEO_ID" --subtitle
```

This will:
1. Download the audio as MP3
2. Send it to OpenAI Whisper API for transcription
3. Generate an SRT file with the same name as the audio file

#### Word-level timestamps (more precise)

```bash
yt-audio "https://www.youtube.com/watch?v=VIDEO_ID" -s -g word
```

Word-level timestamps provide more granular subtitle timing, useful for karaoke-style subtitles or precise synchronization.

#### Example output

```bash
$ yt-audio "https://youtu.be/dQw4w9WgXcQ" -s

Downloading audio from: https://youtu.be/dQw4w9WgXcQ
Rick Astley - Never Gonna Give You Up.mp3 ████████████ 100.0%

Success! Audio saved to: Rick Astley - Never Gonna Give You Up.mp3

Generating subtitles...
Transcribing audio with Whisper API...
Converting to SRT format...
Subtitles saved to: Rick Astley - Never Gonna Give You Up.srt
```

### Timestamp Granularity Options

- **segment** (default): Groups text into natural segments (sentences/phrases)
  - Best for: General viewing, lower API cost, faster processing
  - Example: "Hello, how are you today?"

- **word**: Individual word-level timestamps
  - Best for: Karaoke, language learning, precise synchronization
  - Example: "Hello," (0.0-0.5s) "how" (0.5-0.8s) "are" (0.8-1.0s)...

### Limitations

- **File size limit**: Audio files must be under 25MB (Whisper API limit)
- **API costs**: Transcription uses OpenAI credits ($0.006 per minute as of Dec 2024)
- **Network required**: Active internet connection needed for API calls

### Subtitle File Format

Generated files use the SRT (SubRip) format:

```
1
00:00:00,000 --> 00:00:05,000
First subtitle text

2
00:00:05,000 --> 00:00:10,000
Second subtitle text
```

SRT files are compatible with most video players (VLC, MPV, MPC-HC) and video editors.

### Troubleshooting Subtitles

#### "OPENAI_API_KEY not found" error

```
Error: OPENAI_API_KEY not found in .env file
Please create a .env file with: OPENAI_API_KEY=your-api-key-here
```

**Solution**: Create a `.env` file in your current directory with your OpenAI API key:
```bash
echo "OPENAI_API_KEY=your-actual-api-key-here" > .env
```

#### "Audio file too large for Whisper API" error

```
Error: Audio file is 32.5MB, exceeds Whisper API limit of 25MB
```

**Solution**: The audio file exceeds the 25MB limit. Options:
- Use a shorter video
- Lower the audio quality (though yt-audio already uses reasonable 192kbps)
- Split the video into smaller segments

#### API rate limit errors

If you encounter rate limit errors, wait a few moments and try again. Check your API quota at [https://platform.openai.com/account/usage](https://platform.openai.com/account/usage).

#### Graceful degradation

If subtitle generation fails for any reason, **your audio file is still saved**. The tool will show an error message but won't delete the downloaded audio.

## Troubleshooting

### "FFmpeg not found" error

Make sure FFmpeg is installed and available in your system PATH. Run `ffmpeg -version` to verify.

### "Invalid or unsupported URL" error

Ensure you're using a valid URL from a supported platform (YouTube or Facebook). See the "Supported URL Formats" section for examples.

### Permission denied error

Make sure you have write permissions to the output directory.

### Download fails or hangs

- Check your internet connection
- The video might be age-restricted, private, or region-locked
- Try updating yt-dlp: `uv pip install --upgrade yt-dlp`

## Development

### Project Structure

```
yt_sub/
├── src/
│   └── yt_audio/
│       ├── __init__.py      # Package version
│       ├── cli.py           # Command-line interface
│       ├── config.py        # Configuration constants
│       ├── downloader.py    # Download logic with yt-dlp
│       └── utils.py         # Utility functions
├── pyproject.toml          # Project configuration
└── README.md               # This file
```

### Running in Development Mode

```bash
# Run directly with uv
uv run yt-audio "URL"

# Or activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
yt-audio "URL"
```

## Dependencies

- **yt-dlp** - Modern YouTube and Facebook downloader
- **click** - CLI framework
- **rich** - Terminal formatting and progress bars
- **openai** - OpenAI API client for Whisper transcription
- **python-dotenv** - Environment variable management
- **FFmpeg** (external) - Audio/video processing

## License

This project is provided as-is for educational and personal use.

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for the powerful YouTube and Facebook downloading capabilities
- [Click](https://click.palletsprojects.com/) for the elegant CLI framework
- [Rich](https://github.com/Textualize/rich) for beautiful terminal output
- [OpenAI](https://openai.com/) for the Whisper API
