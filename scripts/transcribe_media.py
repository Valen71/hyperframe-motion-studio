#!/usr/bin/env python3
"""Transcribe audio/video locally with free faster-whisper and export word-timed SRT/JSON."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def segments_to_data(segments) -> list[dict]:
    rows = []
    for segment in segments:
        words = []
        for word in (getattr(segment, "words", None) or []):
            words.append({
                "text": word.word.strip(),
                "start": round(float(word.start), 3),
                "end": round(float(word.end), 3),
                "probability": round(float(word.probability), 4) if word.probability is not None else None,
            })
        rows.append({
            "start": round(float(segment.start), 3),
            "end": round(float(segment.end), 3),
            "text": segment.text.strip(),
            "words": words,
        })
    return rows


def write_srt(rows: list[dict], path: Path, word_level: bool = True) -> None:
    entries = []
    for row in rows:
        items = row["words"] if word_level and row["words"] else [row]
        for item in items:
            text = item["text"] if "text" in item else row["text"]
            if not text:
                continue
            entries.append((item["start"], item["end"], text))
    lines = []
    for index, (start, end, text) in enumerate(entries, 1):
        lines.extend([str(index), f"{timestamp(start)} --> {timestamp(end)}", text, ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--model", default="base", choices=["tiny", "base", "small", "medium", "large-v3"])
    parser.add_argument("--language", default=None, help="Language code, e.g. id or en; auto-detect if omitted")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--output-dir", type=Path, default=Path("output/transcription"))
    args = parser.parse_args()
    if not args.input.is_file():
        print(f"ERROR: input not found: {args.input}", file=sys.stderr)
        return 2
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Install free dependency: python -m pip install -r requirements-whisper.txt", file=sys.stderr)
        return 3

    try:
        model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
        segments, info = model.transcribe(
            str(args.input), language=args.language, word_timestamps=True,
            vad_filter=True, beam_size=5
        )
        rows = segments_to_data(segments)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "source": args.input.name,
            "language": info.language,
            "language_probability": round(float(info.language_probability), 4),
            "model": args.model,
            "word_timestamps": True,
            "segments": rows,
        }
        (args.output_dir / "transcript.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
        )
        write_srt(rows, args.output_dir / "subtitles-word-level.srt", word_level=True)
        write_srt(rows, args.output_dir / "subtitles-segment-level.srt", word_level=False)
        print(json.dumps({k: v for k, v in payload.items() if k != "segments"}, indent=2))
        print(f"Exported {len(rows)} segments to {args.output_dir}")
        return 0
    except Exception as exc:
        print(f"ERROR during transcription: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
