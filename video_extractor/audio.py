"""Audio extraction using ffmpeg."""

import os
import subprocess
import sys
from typing import Optional


class AudioExtractor:
    """Extract WAV audio from video file using ffmpeg."""

    def __init__(self, ffmpeg_path: Optional[str] = None):
        """
        Args:
            ffmpeg_path: Path to ffmpeg binary. If None, auto-locate.
        """
        self.ffmpeg = ffmpeg_path or self._locate_ffmpeg()

    @staticmethod
    def _locate_ffmpeg() -> str:
        """Auto-detect ffmpeg binary location."""
        # 1) imageio-ffmpeg (bundled Python package)
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            pass

        # 2) PATH
        for name in ["ffmpeg", "ffmpeg.exe"]:
            result = subprocess.run(
                ["where", name] if sys.platform == "win32" else ["which", name],
                capture_output=True, text=True,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip().split("\n")[0]

        # 3) Common npm location
        npm_candidates = []
        search_paths = [os.getcwd()]
        home = os.path.expanduser("~")
        for root, _, _ in os.walk(home, followlinks=False):
            if "node_modules" in root and "@ffmpeg-installer" in root:
                npm_candidates.append(root)
            if len(npm_candidates) >= 3:
                break

        if sys.platform == "win32":
            ffmpeg_name = "ffmpeg.exe"
        else:
            ffmpeg_name = "ffmpeg"

        for path in npm_candidates:
            candidate = os.path.join(path, ffmpeg_name)
            if os.path.exists(candidate):
                return candidate

        raise FileNotFoundError(
            "ffmpeg not found. Install it via:\n"
            "  pip install imageio-ffmpeg\n"
            "  or: npm install @ffmpeg-installer/ffmpeg\n"
            "  or: brew install ffmpeg / winget install ffmpeg"
        )

    def extract(
        self,
        video_path: str,
        output_path: str,
        sample_rate: int = 16000,
        channels: int = 1,
    ) -> str:
        """
        Extract audio track from video as WAV.

        Args:
            video_path: Path to input video file.
            output_path: Path for output WAV file.
            sample_rate: Audio sample rate (Hz). Default 16000 (optimal for Whisper).
            channels: Audio channels. Default 1 (mono).

        Returns:
            Path to the extracted audio file.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")

        cmd = [
            self.ffmpeg,
            "-i", video_path,
            "-vn",                          # no video
            "-acodec", "pcm_s16le",         # PCM 16-bit
            "-ar", str(sample_rate),        # target sample rate
            "-ac", str(channels),           # mono
            output_path,
            "-y",                           # overwrite
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )

        if not os.path.exists(output_path):
            raise RuntimeError(
                f"Audio extraction failed.\n"
                f"STDERR: {result.stderr[:500] if result.stderr else '(none)'}"
            )

        return output_path
