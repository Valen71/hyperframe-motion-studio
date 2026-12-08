#!/usr/bin/env python3
"""Rank candidate short clips from a faster-whisper transcript (heuristic, not virality prediction)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HOOK_TERMS = {
    "id": {"ternyata", "rahasia", "kenapa", "bagaimana", "jangan", "ingat", "kuncinya",
           "kesalahan", "berhenti", "percaya", "akhirnya", "paling", "terbaik", "terburuk",
           "cinta", "hidup", "sukses", "gagal", "takut", "bahagia", "ikhlas"},
    "en": {"secret", "why", "how", "never", "stop", "remember", "mistake", "truth",
           "finally", "best", "worst", "love", "life", "success", "failure"},
}


def rank_segments(payload: dict, min_duration: float = 15.0, max_duration: float = 60.0) -> list[dict]:
    segments = payload.get("segments", [])
    if not segments:
        return []
    language = (payload.get("language") or "id").split("-")[0].lower()
    terms = HOOK_TERMS.get(language, HOOK_TERMS["id"])
    candidates = []
    for start_index, first in enumerate(segments):
        start = float(first.get("start", 0))
        words = []
        text_parts = []
        for last in segments[start_index:]:
            end = float(last.get("end", start))
            if end - start > max_duration:
                break
            text_parts.append(last.get("text", "").strip())
            words.extend(last.get("words", []))
            duration = end - start
            if duration < min_duration:
                continue
            combined = " ".join(text_parts).strip()
            tokens = re.findall(r"[\\w']+", combined.lower())
            if not tokens:
                continue
            hook_hits = sum(1 for token in tokens if token in terms)
            question_bonus = 1 if "?" in combined else 0
            emphasis_bonus = 1 if "!" in combined else 0
            word_count = len(words) if words else len(tokens)
            density = word_count / max(duration, 1)
            # Transparent editorial heuristic; score is for sorting, not a quality guarantee.
            score = min(40, hook_hits * 8) + question_bonus * 8 + emphasis_bonus * 4
            score += min(20, density * 10)
            score += 8 if 20 <= duration <= 45 else 0
            candidates.append({
                "start": round(start, 3), "end": round(end, 3),
                "duration": round(duration, 3), "score": round(score, 2),
                "text": combined, "word_count": word_count,
                "reasons": [reason for condition, reason in [
                    (hook_hits > 0, f"{hook_hits} keyword hook(s)"),
                    (question_bonus > 0, "question framing"),
                    (emphasis_bonus > 0, "emphasis punctuation"),
                    (20 <= duration <= 45, "fits 20–45 second target"),
                ] if condition],
            })
    # Prefer distinct windows; avoid returning many near-identical overlapping options.
    candidates.sort(key=lambda item: (-item["score"], -item["duration"], item["start"]))
    selected = []
    for candidate in candidates:
        if all(candidate["end"] <= chosen["start"] or candidate["start"] >= chosen["end"]
               for chosen in selected):
            selected.append(candidate)
        if len(selected) >= 10:
            break
    return sorted(selected, key=lambda item: item["start"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--output", type=Path, default=Path("output/clip-candidates.json"))
    parser.add_argument("--min-duration", type=float, default=15.0)
    parser.add_argument("--max-duration", type=float, default=60.0)
    args = parser.parse_args()
    payload = json.loads(args.transcript.read_text(encoding="utf-8"))
    clips = rank_segments(payload, args.min_duration, args.max_duration)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"method": "heuristic-editorial-ranking", "clips": clips},
                                       ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(f"Ranked {len(clips)} non-overlapping clip candidates: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
