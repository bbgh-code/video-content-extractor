"""Speech-to-text transcription using OpenAI Whisper."""

import os
import sys
from typing import Optional


class Transcriber:
    """Transcribe audio to text using local Whisper model."""

    def __init__(self, model_name: str = "small"):
        """
        Args:
            model_name: Whisper model size — "tiny", "base", "small", "medium", "large".
                        "small" is recommended for Chinese/English (fast + accurate).
        """
        self.model_name = model_name
        self._model = None

    def _load_model(self):
        """Lazy-load Whisper model."""
        if self._model is not None:
            return self._model

        try:
            import whisper
        except ImportError:
            print("ERROR: openai-whisper not installed.")
            print("Run: pip install openai-whisper")
            sys.exit(1)

        print(f"[whisper] Loading model '{self.model_name}' (first time may download ~500MB)...")
        self._model = whisper.load_model(self.model_name)
        print("[whisper] Model loaded.")
        return self._model

    def transcribe(
        self,
        audio_path: str,
        output_path: str,
        language: str = "zh",
        verbose: bool = False,
    ) -> str:
        """
        Transcribe audio file and save transcript.

        Args:
            audio_path: Path to WAV audio file (16kHz mono recommended).
            output_path: Path to save transcript text file.
            language: Language code — "zh" for Chinese, "en" for English.
            verbose: Show progress bars.

        Returns:
            Full transcript text.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")

        model = self._load_model()

        print(f"[whisper] Transcribing: {audio_path}  [language={language}]")
        result = model.transcribe(
            audio_path,
            language=language,
            verbose=verbose,
        )

        transcript_text = result["text"].strip()

        # Build timestamped segments
        segments_text = ""
        for seg in result.get("segments", []):
            start, end, text = seg["start"], seg["end"], seg["text"].strip()
            sm, ss = divmod(int(start), 60)
            em, es = divmod(int(end), 60)
            segments_text += f"[{sm:02d}:{ss:02d} - {em:02d}:{es:02d}] {text}\n"

        # Write output
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("=== FULL TRANSCRIPT ===\n\n")
            f.write(transcript_text)
            f.write("\n\n=== TIMESTAMPED SEGMENTS ===\n\n")
            f.write(segments_text)

        duration_min = len(transcript_text) / 300  # rough estimate
        print(f"[whisper] Done. ~{duration_min:.0f} min of speech, "
              f"{len(transcript_text)} chars → {output_path}")

        return transcript_text
