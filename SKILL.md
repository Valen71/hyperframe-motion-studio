---
name: hyperframe-motion-studio
version: 0.1.0
description: Local-first motion-design video workflow with optional Earshot-generated sound effects.
---

# HyperFrame Motion Studio — project skill

## Goal

Build polished, frame-accurate motion videos from user-authorized footage. Prefer local/free tools. Keep source media unchanged and write outputs separately.

## Workflow

1. Inspect available source media and technical metadata.
2. Confirm the intended output ratio from the task; default social video to 9:16 when appropriate.
3. Build scenes with deterministic frame/time-based animation.
4. Add captions only from reliable transcript timing; do not invent word-level timestamps.
5. Use Earshot for selected sound-effect cues only. It does not replace music, narration, or dialogue.
6. Render a short preview before a full export when practical.
7. Validate the actual MP4 with ffprobe and decode it; inspect representative frames and listen to audio.
8. Report unresolved defects and limitations honestly.

## Earshot

Install the base CPU package from the official GitHub repository:

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
earshot doctor
```

Generate project cues:

```bash
python scripts/generate_sfx.py --config config/sfx-cues.example.json
```

Use WAV outputs by default. Do not install the optional listening models unless a task specifically requires them.

## Quality rules

- Dialogue remains intelligible; SFX must not mask speech.
- Do not add an effect to every caption. Each cue must support a visual event.
- Keep animation seekable and deterministic.
- Check output dimensions, frame rate, duration, video/audio streams, and decode success.
- Never claim a render or integration test succeeded unless it was actually run and verified.

## Project status

This file is a starter skill. The original user-supplied HyperFrame archive and its preset pack must still be imported before this repository can be considered a complete port of the user's original studio.
