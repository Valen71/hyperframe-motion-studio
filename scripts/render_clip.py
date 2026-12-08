#!/usr/bin/env python3
"""Render a selected transcript candidate as a vertical MP4 with word-synced ASS karaoke captions."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


STYLES = {
    "podcast": {"font": "Arial", "size": 74, "primary": "&H00FFFFFF", "highlight": "&H0000D7FF", "outline": 5},
    "cinematic": {"font": "Arial", "size": 68, "primary": "&H00F5F0E8", "highlight": "&H0068ADD8", "outline": 4},
    "bold": {"font": "Arial", "size": 82, "primary": "&H00FFFFFF", "highlight": "&H0000D7FF", "outline": 6},
}


def ass_time(seconds: float) -> str:
    total = max(0, round(seconds * 100))
    hours, rem = divmod(total, 360000)
    minutes, rem = divmod(rem, 6000)
    secs, centis = divmod(rem, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{centis:02}"


def ass_escape(value: str) -> str:
    return value.replace("\\", r"\\").replace("{", r"\\{").replace("}", r"\\}").replace("\n", " ")


def make_ass(transcript: dict, start: float, end: float, style: str = "podcast") -> str:
    cfg = STYLES[style]
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,{cfg['font']},{cfg['size']},{cfg['primary']},{cfg['highlight']},&HAA000000,&H80000000,-1,0,1,{cfg['outline']},2,2,70,70,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for segment in transcript.get("segments", []):
        words = segment.get("words") or []
        if not words:
            continue
        visible = [w for w in words if float(w["end"]) > start and float(w["start"]) < end]
        if not visible:
            continue
        event_start = max(start, float(visible[0]["start"]))
        event_end = min(end, float(visible[-1]["end"]))
        tags = []
        for word in visible:
            word_start = max(event_start, float(word["start"]))
            word_end = min(event_end, float(word["end"]))
            duration_cs = max(1, round((word_end - word_start) * 100))
            tags.append(f"{{\\k{duration_cs}}}{ass_escape(word.get('text', '').strip())}")
        text = " ".join(tags)
        events.append(f"Dialogue: 0,{ass_time(event_start-start)},{ass_time(event_end-start)},Karaoke,,0,0,0,,{text}")
    return header + "\n".join(events) + "\n"


def render(input_path: Path, transcript_path: Path, candidates_path: Path, candidate_index: int,
           output: Path, style: str = "podcast", width: int = 1080, height: int = 1920) -> None:
    transcript = json.loads(transcript_path.read_text(encoding="utf-8"))
    candidate_data = json.loads(candidates_path.read_text(encoding="utf-8"))
    clips = candidate_data.get("clips", [])
    if candidate_index < 0 or candidate_index >= len(clips):
        raise ValueError(f"Candidate index must be between 0 and {len(clips)-1}")
    clip = clips[candidate_index]
    start, end = float(clip["start"]), float(clip["end"])
    duration = end - start
    if duration <= 0:
        raise ValueError("Candidate duration must be positive")
    output.parent.mkdir(parents=True, exist_ok=True)
    ass_path = output.with_suffix(".ass")
    ass_path.write_text(make_ass(transcript, start, end, style), encoding="utf-8")
    # ASS subtitle path is escaped for FFmpeg filter syntax.
    subtitle_arg = str(ass_path.resolve()).replace("\\", "/").replace(":", r"\\:").replace("'", r"\\'")
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,subtitles='{subtitle_arg}'"
    command = [
        "ffmpeg", "-hide_banner", "-y", "-ss", str(start), "-i", str(input_path),
        "-t", str(duration), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-5000:])
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FFmpeg completed without producing a non-empty MP4")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--transcript", type=Path, default=Path("output/transcription/transcript.json"))
    parser.add_argument("--candidates", type=Path, default=Path("output/clip-candidates.json"))
    parser.add_argument("--candidate", type=int, default=0, help="Zero-based candidate index")
    parser.add_argument("--output", type=Path, default=Path("output/final/clip-vertical.mp4"))
    parser.add_argument("--style", choices=sorted(STYLES), default="podcast")
    args = parser.parse_args()
    for path in (args.input, args.transcript, args.candidates):
        if not path.is_file():
            parser.error(f"File not found: {path}")
    try:
        render(args.input, args.transcript, args.candidates, args.candidate, args.output, args.style)
        print(f"Rendered vertical MP4: {args.output}")
        return 0
    except Exception as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
