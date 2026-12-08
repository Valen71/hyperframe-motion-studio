#!/usr/bin/env python3
"""Generate project SFX WAVs through the installed Earshot CLI."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def load_config(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit("Config must be a JSON object.")
    if isinstance(data.get("cues"), list):
        return {"output_dir": data.get("output_dir", "public/sfx"), "cues": data["cues"]}
    if isinstance(data.get("sounds"), list):
        # Native Earshot spec shape used by the original HyperFrame package.
        return {
            "output_dir": data.get("output_dir", "public/sfx"),
            "cues": [
                {"id": item.get("name"), "description": item.get("want")}
                for item in data["sounds"] if isinstance(item, dict)
            ],
        }
    raise SystemExit("Config must contain either a 'cues' array or Earshot 'sounds' array.")


def validate_cues(cues: list[Any]) -> None:
    seen: set[str] = set()
    for index, cue in enumerate(cues):
        if not isinstance(cue, dict):
            raise SystemExit(f"cues[{index}] must be an object.")
        cue_id = cue.get("id")
        description = cue.get("description")
        if not isinstance(cue_id, str) or not cue_id.strip():
            raise SystemExit(f"cues[{index}].id must be a non-empty string.")
        if cue_id in seen:
            raise SystemExit(f"Duplicate cue id: {cue_id}")
        seen.add(cue_id)
        if any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for ch in cue_id):
            raise SystemExit(f"Unsafe cue id '{cue_id}'; use letters, digits, '-' or '_'.")
        if not isinstance(description, str) or not description.strip():
            raise SystemExit(f"cues[{index}].description must be a non-empty string.")
        seed = cue.get("seed")
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
            raise SystemExit(f"cues[{index}].seed must be an integer.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("config/sfx-cues.example.json"))
    parser.add_argument("--overwrite", action="store_true", help="replace existing WAV outputs")
    args = parser.parse_args()

    earshot = shutil.which("earshot")
    if not earshot:
        print("Earshot CLI not found. Install it with:", file=sys.stderr)
        print('python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"', file=sys.stderr)
        return 2

    config = load_config(args.config)
    cues = config["cues"]
    validate_cues(cues)

    output_dir = Path(config.get("output_dir", "public/sfx"))
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {"generator": "earshot", "format": "wav", "cues": []}
    failures = 0

    for cue in cues:
        target = output_dir / f"{cue['id']}.wav"
        if target.exists() and not args.overwrite:
            print(f"SKIP exists: {target} (use --overwrite to replace)")
            manifest["cues"].append({"id": cue["id"], "file": str(target), "status": "skipped_existing"})
            continue

        command = [earshot, "make", cue["description"], "-o", str(target)]
        if cue.get("sound"):
            command.extend(["--sound", str(cue["sound"])])
        if cue.get("seed") is not None:
            command.extend(["--seed", str(cue["seed"])])
        print("RUN:", " ".join(command))
        result = subprocess.run(command, text=True, capture_output=True, check=False)
        if result.stdout:
            print(result.stdout.rstrip())
        if result.stderr:
            print(result.stderr.rstrip(), file=sys.stderr)

        valid = result.returncode == 0 and target.is_file() and target.stat().st_size > 44
        status = "generated" if valid else "failed"
        if not valid:
            failures += 1
        manifest["cues"].append({
            "id": cue["id"],
            "description": cue["description"],
            "file": str(target),
            "seed": cue.get("seed"),
            "status": status,
            "returncode": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip()
        })

    manifest_path = output_dir / "earshot-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Manifest: {manifest_path}")
    print(f"Generated/retained: {sum(c['status'] in ('generated', 'skipped_existing') for c in manifest['cues'])}; failed: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
