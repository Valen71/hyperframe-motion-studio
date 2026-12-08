# HYPERFRAME MOTION STUDIO

Standalone agent skill for producing editable HyperFrames videos with a free, local-first workflow, plus optional Earshot-generated sound effects.

## Contents

- `SKILL.md` — original HyperFrame Motion Studio skill v1.1.0.
- `references/style-presets.md` — the complete 19 art-direction presets.
- `references/earshot-integration.md` — Earshot installation, cue generation, timing, and verification.
- `templates/README.md` — safe project scaffold notes.
- `templates/earshot-sfx.example.json` — original Earshot sound-spec example.
- `scripts/generate_sfx.py` — optional adapter that generates WAV cues from either this repo's cue manifest or the original Earshot `sounds/want` format.
- `config/sfx-cues.example.json` — sample cue manifest.
- `tests/` — adapter configuration tests.

## Install the skill

Copy this folder into the skills directory used by your coding agent. For Codex, a project-level skill can live at:

`.agents/skills/hyperframe-motion-studio/SKILL.md`

For a global skill, use the global skills directory supported by your installed agent. Restart or refresh the agent, then ask it to use `hyperframe-motion-studio`.

The official HyperFrames core skill is complementary. Update it from your actual HyperFrames project directory using the current supported CLI command; verify with `npx hyperframes --help` before running any updater.

## Local prerequisites

- Node.js 22.19+ (verify against current CLI documentation)
- FFmpeg and FFprobe on PATH
- HyperFrames CLI via `npx hyperframes`
- Python 3.10+ only if using Earshot

## Earshot SFX integration

Install the base CPU-only package from its official GitHub repository (not the similarly named PyPI package):

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
earshot doctor
```

Generate the sample cue set:

```bash
python scripts/generate_sfx.py --config config/sfx-cues.example.json
```

The adapter writes WAV files to `public/sfx/` and a JSON manifest. Existing WAVs are not overwritten unless `--overwrite` is passed. The original Earshot spec format in `templates/earshot-sfx.example.json` is also supported by the adapter when passed with `--config`.

Earshot creates sound effects, not speech or a complete music score. Optional listening-model extras are not installed by this workflow.

## Current verification status

- Repository files: committed and individually fetched back from GitHub.
- Earshot integration code and instructions: committed.
- Earshot package installation and actual SFX generation: **not yet run in this session**.
- HyperFrames CLI install, preview, and MP4 render: **not yet run in this session**.
- Original 19 preset definitions: included as art-direction guides; they are not claims that all effects are already implemented as runtime components.

This repository contains the original supplied skill archive's text files plus an additional Earshot CLI adapter and basic CI checks. It is not yet a verified runnable HyperFrames video project. Start from the official HyperFrames scaffold as documented in `templates/README.md`, then test on the target computer.
