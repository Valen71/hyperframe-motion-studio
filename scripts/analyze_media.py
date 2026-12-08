#!/usr/bin/env python3
"""Inspect media streams, scene changes and silent audio intervals with FFmpeg."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def parse_scene_times(log: str) -> list[float]:
    """Extract selected-frame timestamps emitted by FFmpeg showinfo."""
    return [round(float(value), 3) for value in re.findall(r"pts_time:([0-9]+(?:\\.[0-9]+)?)", log)]


def parse_silence_events(log: str) -> list[dict]:
    """Pair silencedetect start/end events into intervals."""
    intervals: list[dict] = []
    start = None
    for line in log.splitlines():
        found_start = re.search(r"silence_start: ([0-9.]+)", line)
        found_end = re.search(r"silence_end: ([0-9.]+)", line)
        if found_start:
            start = float(found_start.group(1))
        if found_end and start is not None:
            end = float(found_end.group(1))
            intervals.append({"start_seconds": round(start, 3), "end_seconds": round(end, 3),
                              "duration_seconds": round(max(0.0, end - start), 3)})
            start = None
    return intervals


def inspect_media(source: Path) -> dict:
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe was not found. Install FFmpeg (includes FFprobe) and retry.")

    command = [
        ffprobe, "-v", "error", "-show_entries",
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

    report = {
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
            {"codec": s.get("codec_name"), "sample_rate": s.get("sample_rate"),
             "channels": s.get("channels"), "channel_layout": s.get("channel_layout")}
            for s in audio
        ],
        "has_video": video is not None,
        "has_audio": bool(audio),
    }

    ffmpeg = shutil.which("ffmpeg")
    report["analysis"] = {"scene_detection": "skipped", "silence_detection": "skipped"}
    if ffmpeg and video:
        scene_cmd = [
            ffmpeg, "-hide_banner", "-i", str(source), "-an",
            "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"
        ]
        scene_result = subprocess.run(scene_cmd, capture_output=True, text=True, check=False)
        report["scene_changes_seconds"] = parse_scene_times(scene_result.stderr)
        report["analysis"]["scene_detection"] = "completed" if scene_result.returncode == 0 else "failed"
    if ffmpeg and audio:
        silence_cmd = [
            ffmpeg, "-hide_banner", "-i", str(source), "-vn",
            "-af", "silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"
        ]
        silence_result = subprocess.run(silence_cmd, capture_output=True, text=True, check=False)
        report["silence_intervals"] = parse_silence_events(silence_result.stderr)
        report["analysis"]["silence_detection"] = "completed" if silence_result.returncode == 0 else "failed"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Source video or audio file")
    parser.add_argument("--output", type=Path, default=Path("output/media-report.json"))
    args = parser.parse_args()
    try:
        report = inspect_media(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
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
