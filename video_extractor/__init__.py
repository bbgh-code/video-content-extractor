"""
Video Content Extractor — extract subtitles & summarize any video, fully local.

Pipeline: URL → yt-dlp download → ffmpeg extract audio → Whisper transcribe → text output.

No API key, no login, no cloud. Works with Douyin, Bilibili, YouTube, and any local MP4.
"""

__version__ = "1.0.0"
__all__ = ["Downloader", "AudioExtractor", "Transcriber", "Pipeline"]
