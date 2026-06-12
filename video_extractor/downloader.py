"""Video downloader using yt-dlp."""

import json
import os
import subprocess
import sys
from typing import Optional


class Downloader:
    """Download video and extract metadata from any supported URL."""

    def __init__(self):
        self._check_deps()

    @staticmethod
    def _check_deps():
        try:
            import yt_dlp  # noqa: F401
        except ImportError:
            print("ERROR: yt-dlp not installed. Run: pip install yt-dlp")
            sys.exit(1)

    def get_metadata(self, url: str) -> dict:
        """Fetch video metadata without downloading."""
        python = sys.executable
        result = subprocess.run(
            [python, "-m", "yt_dlp", "--dump-json", url],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"yt-dlp metadata failed:\n{result.stderr}")

        raw = json.loads(result.stdout.strip().split("\n")[-1])
        return {
            "title": raw.get("title", "Unknown"),
            "uploader": raw.get("uploader") or raw.get("channel", "Unknown"),
            "duration": raw.get("duration", 0),
            "duration_str": raw.get("duration_string", ""),
            "tags": raw.get("tags", []),
            "description": raw.get("description", ""),
            "view_count": raw.get("view_count", 0),
            "like_count": raw.get("like_count", 0),
            "formats": [f.get("format_id", "") for f in raw.get("formats", [])[:5]],
        }

    def download(
        self,
        url: str,
        output: str,
        quality: str = "best[height<=720]",
        timeout: int = 300,
    ) -> str:
        """Download video, return path to saved file."""
        python = sys.executable
        out_template = os.path.splitext(output)[0] + ".%(ext)s"

        cmd = [
            python, "-m", "yt_dlp",
            "-f", quality,
            "-o", out_template,
            url,
        ]
        print(f"[download] {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=False, timeout=timeout)

        if result.returncode != 0:
            raise RuntimeError("Download failed — check URL or network.")

        # Find the downloaded file
        for ext in ["mp4", "webm", "mkv", "flv", "mov"]:
            candidate = os.path.splitext(output)[0] + f".{ext}"
            if os.path.exists(candidate):
                return candidate

        raise FileNotFoundError(f"Downloaded file not found near: {output}")

    def download_with_format_id(
        self, url: str, format_id: str, output: str, timeout: int = 300
    ) -> str:
        """Download with a specific format ID (useful for Douyin)."""
        return self.download(url, output, quality=format_id, timeout=timeout)
