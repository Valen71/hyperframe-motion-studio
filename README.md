# HyperFrame Motion Studio

An open, local-first motion-design and video-rendering workspace with an optional **Earshot** sound-effects adapter.

> Status: starter integration scaffold. The repository is newly created and is not yet a tested video editor. The original HyperFrame Motion Studio archive / 19-preset source package has not yet been imported into this repository.

## Goals

- Keep the project free and local-first.
- Treat HyperFrame as the scene/motion authoring and rendering layer.
- Use Earshot for generated sound effects (SFX), not dialogue, narration, or full music.
- Keep original source media untouched.
- Validate generated assets and final renders before calling them complete.

## Earshot integration

Earshot is an optional Python CLI dependency. The base install is CPU-only and does not require the optional listening models.

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
earshot doctor
earshot make "a short cinematic whoosh with a soft airy tail" -o public/sfx/whoosh.wav
```

Generate a cue list:

```bash
python scripts/generate_sfx.py --config config/sfx-cues.example.json
```

The adapter invokes `earshot make` for each cue, writes WAV files, and records a JSON manifest. See [docs/EARSHOT_INTEGRATION.md](docs/EARSHOT_INTEGRATION.md).

## Requirements

- Python 3.10+
- Earshot installed from the official GitHub repository
- FFmpeg/ffprobe for video rendering and for audio formats other than WAV/FLAC
- Node.js / HyperFrames runtime requirements will be pinned after the source HyperFrame package is imported and its current docs are checked.

## Repository map

```text
config/       Example sound-cue manifest
docs/         Integration and validation notes
scripts/      Earshot CLI adapter
public/sfx/   Generated WAV files (not committed by default)
tests/        Adapter tests
```

## Safety and quality rules

- Do not commit user footage, private media, API keys, or generated large binaries.
- WAV is the default output to avoid requiring FFmpeg for SFX generation.
- Earshot's optional listening/model extras are not installed by the base workflow.
- SFX must be synchronized to meaningful visual events and must not mask dialogue.
- Do not claim a render passed until the MP4 exists, decodes, and its video/audio streams and metadata are checked.

## Upstream projects

- [Earshot](https://github.com/Leonxlnx/earshot) — MIT-licensed SFX generation tool.
- [HyperFrames](https://hyperframes.studio/) — motion/video workflow reference. This repository does not copy proprietary templates or assets.

## Current limitations

This first commit establishes the integration scaffold only. It does not yet contain the user's original HyperFrame `SKILL.md`, the complete preset library, or a verified MP4 render. Those should be imported and tested next.
