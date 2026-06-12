"""Orchestrator — runs the full pipeline in one call."""

import os
import tempfile
from typing import Optional

from .downloader import Downloader
from .audio import AudioExtractor
from .transcriber import Transcriber


class Pipeline:
    """End-to-end video → transcript pipeline."""

    def __init__(
        self,
        work_dir: Optional[str] = None,
        model: str = "small",
        keep_audio: bool = False,
        keep_video: bool = False,
    ):
        """
        Args:
            work_dir: Working directory for temp files. Uses system temp if None.
            model: Whisper model size.
            keep_audio: Keep the extracted WAV file after transcription.
            keep_video: Keep the downloaded video file after extraction.
        """
        self.work_dir = work_dir or tempfile.mkdtemp(prefix="video_extract_")
        os.makedirs(self.work_dir, exist_ok=True)
        self.model = model
        self.keep_audio = keep_audio
        self.keep_video = keep_video

        self.downloader = Downloader()
        self.audio_extractor = AudioExtractor()
        self.transcriber = Transcriber(model_name=model)

    def run_url(self, url: str, language: str = "zh") -> dict:
        """Process an online video URL end-to-end."""
        print(f"\n{'='*60}")
        print(f"Video Content Extractor v1.0")
        print(f"{'='*60}\n")

        # Step 1: Metadata
        print("[1/4] Fetching metadata...")
        meta = self.downloader.get_metadata(url)
        print(f"  Title:   {meta['title']}")
        print(f"  Author:  {meta['uploader']}")
        dur_str = meta["duration_str"] or f"{meta['duration']:.0f}s"
        print(f"  Length:  {dur_str}")
        tags = ", ".join(meta.get("tags", [])[:5])
        if tags:
            print(f"  Tags:    {tags}")

        # Step 2: Download
        print("\n[2/4] Downloading video...")
        video_path = os.path.join(self.work_dir, "video")
        video_path = self.downloader.download(url, video_path)
        print(f"  Saved:   {video_path}")

        # Step 3: Extract audio
        print("\n[3/4] Extracting audio...")
        audio_path = os.path.join(self.work_dir, "audio.wav")
        self.audio_extractor.extract(video_path, audio_path)
        size_mb = os.path.getsize(audio_path) / (1024 * 1024)
        print(f"  Audio:   {audio_path} ({size_mb:.1f} MB)")

        # Cleanup video if not keeping
        if not self.keep_video:
            os.remove(video_path)
            print(f"  (video removed — use --keep-video to retain)")

        # Step 4: Transcribe
        print("\n[4/4] Transcribing with Whisper...")
        transcript_path = os.path.join(self.work_dir, "transcript.txt")
        text = self.transcriber.transcribe(audio_path, transcript_path, language=language)

        if not self.keep_audio:
            os.remove(audio_path)
            print(f"  (audio removed — use --keep-audio to retain)")

        return {
            "metadata": meta,
            "transcript": text,
            "transcript_path": transcript_path,
        }

    def run_file(self, video_path: str, language: str = "zh") -> dict:
        """Process a local video file end-to-end."""
        print(f"\n{'='*60}")
        print(f"Video Content Extractor v1.0")
        print(f"{'='*60}\n")

        # Step 1: Audio extraction
        print("[1/2] Extracting audio from local file...")
        audio_path = os.path.join(self.work_dir, "audio.wav")
        self.audio_extractor.extract(video_path, audio_path)
        size_mb = os.path.getsize(audio_path) / (1024 * 1024)
        print(f"  Audio:   {audio_path} ({size_mb:.1f} MB)")

        # Step 2: Transcribe
        print("\n[2/2] Transcribing with Whisper...")
        transcript_path = os.path.join(self.work_dir, "transcript.txt")
        text = self.transcriber.transcribe(audio_path, transcript_path, language=language)

        if not self.keep_audio:
            os.remove(audio_path)

        return {
            "metadata": None,
            "transcript": text,
            "transcript_path": transcript_path,
        }
