#!/usr/bin/env python3
"""Inspect a media file with FFprobe and write a portable JSON report."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def inspect_media(source: Path) -> dict:
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe was not found. Install FFmpeg (includes FFprobe) and retry.")

    command = [
        ffprobe, "-v", "error",
        "-show_entries",
        "format=filename,format_name,duration,size,bit_rate:"
        "stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,"
        "sample_rate,channels,channel_layout,bit_rate",
        "-of", "json", str(source),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    payload = json.loads(result.stdout)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    fmt = payload.get("format", {})
    duration = float(fmt["duration"]) if fmt.get("duration") else None

    return {
        "input": str(source),
        "container": fmt.get("format_name"),
        "duration_seconds": duration,
        "size_bytes": int(fmt["size"]) if fmt.get("size") else source.stat().st_size,
        "bitrate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
        "video": ({
            "codec": video.get("codec_name"),
            "width": video.get("width"),
            "height": video.get("height"),
            "frame_rate": video.get("avg_frame_rate") or video.get("r_frame_rate"),
        } if video else None),
        "audio": [
            {
                "codec": s.get("codec_name"),
                "sample_rate": s.get("sample_rate"),
                "channels": s.get("channels"),
                "channel_layout": s.get("channel_layout"),
            }
            for s in audio
        ],
        "has_video": video is not None,
        "has_audio": bool(audio),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Source video or audio file")
    parser.add_argument("--output", type=Path, default=Path("output/media-report.json"))
    args = parser.parse_args()
    try:
        report = inspect_media(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        if not report["has_video"] and not report["audio"]:
            print("ERROR: no audio or video streams were detected", file=sys.stderr)
            return 2
        return 0
    except (FileNotFoundError, RuntimeError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
