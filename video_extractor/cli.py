"""CLI entry point for video-content-extractor.

Usage:
    video-extract URL_OR_FILE [OPTIONS]
    vext URL_OR_FILE [OPTIONS]
"""

import argparse
import sys
import os

from .pipeline import Pipeline


def main():
    parser = argparse.ArgumentParser(
        prog="video-extract",
        description="Extract subtitles & summarize any video — fully local pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  video-extract "https://www.douyin.com/video/7649006399359573937"
  video-extract "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -l en
  video-extract ./my_video.mp4 -o ./output/
  video-extract URL --model medium --keep-audio --keep-video
  vext "https://www.bilibili.com/video/BV1xx411c7mD"

Output:
  transcript.txt     Full transcript with timestamped segments
        """,
    )

    parser.add_argument(
        "input", help="Video URL or path to local MP4/MKV/WEBM file"
    )
    parser.add_argument(
        "-l", "--language", default="zh",
        help="Language code: 'zh' for Chinese, 'en' for English (default: zh)"
    )
    parser.add_argument(
        "-o", "--output-dir", default=None,
        help="Directory for output files (default: system temp)"
    )
    parser.add_argument(
        "-m", "--model", default="small",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: small)"
    )
    parser.add_argument(
        "--keep-audio", action="store_true",
        help="Keep extracted WAV audio file"
    )
    parser.add_argument(
        "--keep-video", action="store_true",
        help="Keep downloaded video file"
    )
    parser.add_argument(
        "--metadata-only", action="store_true",
        help="Only fetch metadata, skip download & transcription"
    )
    parser.add_argument(
        "--version", action="version", version="video-extract 1.0.0"
    )

    args = parser.parse_args()

    target = args.input.strip()

    # Determine if input is URL or local file
    is_url = target.startswith("http://") or target.startswith("https://")

    # Metadata-only mode (URL only)
    if args.metadata_only and is_url:
        from .downloader import Downloader
        d = Downloader()
        meta = d.get_metadata(target)
        print(f"\nTitle:    {meta['title']}")
        print(f"Author:   {meta['uploader']}")
        print(f"Duration: {meta['duration_str'] or f'{meta['duration']:.0f}s'}")
        print(f"Tags:     {', '.join(meta.get('tags', []))}")
        desc = meta.get("description", "")
        if desc:
            print(f"Description:\n{desc[:300]}")
        return 0

    # Full pipeline
    pipe = Pipeline(
        work_dir=args.output_dir,
        model=args.model,
        keep_audio=args.keep_audio,
        keep_video=args.keep_video,
    )

    try:
        if is_url:
            result = pipe.run_url(target, language=args.language)
        else:
            if not os.path.exists(target):
                print(f"ERROR: File not found: {target}", file=sys.stderr)
                return 1
            result = pipe.run_file(target, language=args.language)

        print(f"\n{'='*60}")
        print(f"DONE! Transcript saved to:")
        print(f"  {result['transcript_path']}")
        print(f"{'='*60}\n")

        # Print first 500 chars of transcript as preview
        preview = result["transcript"][:500]
        if len(result["transcript"]) > 500:
            preview += "..."
        print("--- TRANSCRIPT PREVIEW ---")
        print(preview)
        print("--- (see full file above) ---")

    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
