# HYPERFRAME MOTION STUDIO

Standalone HyperFrames motion-design video project with a free, local-first workflow and optional Earshot-generated sound effects.

## First working render

A real demo MP4 has been rendered by GitHub Actions and downloaded for inspection:

- File: `hyperframe-earshot-demo.mp4`
- Duration: 12 seconds
- Canvas: 1080 × 1920 (9:16)
- Video: H.264
- Audio: AAC (Earshot-generated sound effects)
- FFprobe verification: passed
- HyperFrames lint: passed
- Visual inspection: representative frames at 1, 3, 6, 8 and 10.5 seconds inspected
- Output artifact: GitHub Actions run #10, artifact `hyperframe-earshot-demo-mp4` (retained for 7 days)

The first demo is a motion-typography title card, not yet a full-footage editing application. It proves the basic render path and Earshot SFX-to-MP4 pipeline work.

## Contents

- `index.html` — 12-second portrait HyperFrames demo composition.
- `SKILL.md` — HyperFrame Motion Studio skill v1.1.0.
- `references/style-presets.md` — 19 art-direction presets.
- `references/earshot-integration.md` — Earshot installation, cue generation, timing and verification.
- `scripts/generate_sfx.py` — Earshot CLI adapter. Supports the repository cue format and Earshot `sounds/want` spec format, optional catalogue sound IDs and deterministic seeds.\n- `scripts/analyze_media.py` — FFprobe-based source inspection; writes a JSON report with duration, codecs, resolution, frame rate and audio stream details.\n- `.github/workflows/inspect-media.yml` — free GitHub Actions workflow to inspect a source video and publish the report as a 7-day artifact.
- `config/sfx-cues.example.json` — sample demo cue list.
- `templates/earshot-sfx.example.json` — original Earshot sound-spec example.
- `.github/workflows/render-demo.yml` — automatic Earshot generation, HyperFrames lint/render, MP4 verification and artifact upload.
- `tests/` — adapter configuration tests.

## Install the skill

Copy this folder into the skills directory used by your coding agent. For Codex, a project-level skill can live at:

`.agents/skills/hyperframe-motion-studio/SKILL.md`

The official HyperFrames core skill is complementary. In a real project, use the current official scaffold and commands for the installed CLI release.

## Local prerequisites

- Node.js 22.19+
- FFmpeg and FFprobe on PATH
- HyperFrames CLI via `npx hyperframes`
- Python 3.10+ only if using Earshot

## Local render

From the repository root:

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
python scripts/generate_sfx.py --config config/sfx-cues.example.json
npx hyperframes browser --force
npx hyperframes doctor
npx hyperframes lint .
npx hyperframes render --quality draft --fps 30 --output output/hyperframe-earshot-demo.mp4
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of json output/hyperframe-earshot-demo.mp4
```

WAV is used for Earshot SFX. The optional listening-model extra is not installed.

## Free media inspection (FFmpeg + FFprobe)\n\nThe repository includes a source-media inspection workflow. It runs FFmpeg/FFprobe on a free GitHub-hosted runner and saves a JSON report as a 7-day artifact. The local command is:\n\n```bash\npython scripts/analyze_media.py assets/source.mp4 --output output/media-report.json\n```\n\nTo run it in GitHub Actions, place a source file at `assets/source.mp4`, `assets/source.mov` or `assets/source.mkv`, then open **Actions → Inspect source media → Run workflow**. The workflow fails clearly if no source file is present. FFmpeg/FFprobe inspect and transcode media; they do not replace ChatGPT's general-purpose Data Analysis feature.\n\n**Privacy warning:** this repository is public. Do not commit personal or private footage into it. Use a private repository or a local copy for personal footage. GitHub Actions usage is subject to GitHub's free-minute and artifact limits.\n\n## GitHub Actions render

Every push changing the composition, SFX config, adapter or assets runs the render workflow. You can also start it manually from the Actions tab using **Build and render demo video → Run workflow**.

The workflow:
1. installs Node.js, Python, FFmpeg and Earshot's base CPU package;
2. generates three SFX WAV files from the Earshot catalogue;
3. installs HyperFrames' browser runtime;
4. lints the composition;
5. renders an MP4;
6. checks H.264 video, AAC audio, 1080×1920 dimensions and duration with FFprobe;
7. uploads the MP4 and probe report as a 7-day artifact.

## Earshot notes

Earshot generates sound effects, not speech or a complete music score. The base install runs on CPU and does not require the optional listening models. The demo uses explicit catalogue sound IDs for whoosh, boom and glitch cues. Listen to the output and adjust levels/cue choices for each real project.

## Preset library — 19 selectable options

The preset catalog lives in `config/preset-catalog.json`. Each preset has its own named ID, caption typography profile (font family, size, colors, weight and outline), a base art direction, and an honest implementation status.

List the options:

```bash
python scripts/render_clip.py --list-presets
```

Render with a selected preset:

```bash
python scripts/render_clip.py path/to/source.mp4 --preset cinematic-motivation --candidate 0 --output output/final/cinematic.mp4
```

Available preset IDs:

| # | Preset | ID |
|---:|---|---|
| 1 | Podcast Viral | `podcast-viral` |
| 2 | Cinematic Motivation | `cinematic-motivation` |
| 3 | Kinetic Typography | `kinetic-typography` |
| 4 | Documentary Storytelling | `documentary-storytelling` |
| 5 | Advanced Motion Graphics | `advanced-motion-graphics` |
| 6 | Hand-Drawn / Stickman | `hand-drawn-stickman` |
| 7 | Velocity Edit | `velocity-edit` |
| 8 | Glitch Cyberpunk | `glitch-cyberpunk` |
| 9 | 3D Parallax | `3d-parallax` |
| 10 | Whiteboard Explainer | `whiteboard-explainer` |
| 11 | Anime-inspired Edit | `anime-inspired` |
| 12 | News Broadcast | `news-broadcast` |
| 13 | Infographic Animation | `infographic-animation` |
| 14 | Comic Book | `comic-book` |
| 15 | Luxury Editorial | `luxury-editorial` |
| 16 | Vintage Film | `vintage-film` |
| 17 | Vlog Cinematic | `vlog-cinematic` |
| 18 | Music Visualizer | `music-visualizer` |
| 19 | 2D Character Animation | `2d-character-animation` |

**What is selectable now:** all 19 options select a distinct word-karaoke caption profile in the FFmpeg clip renderer. The previous `--style podcast|cinematic|bold` option remains available for backward compatibility.

**Important boundary:** selecting a preset currently changes the caption treatment, not the entire footage treatment. Scene-level motion graphics such as speed ramps, animated maps, 3D depth layers, whiteboard drawing, anime panels, character rigs, audio-reactive graphics, and Earshot cue placement still require their dedicated composition/renderer implementations. The catalog marks these as art-direction recipes so they are not mistaken for completed one-click effects.
 
## Current limitations

- The first verified render is a 12-second motion-typography demo, not yet a complete editor for arbitrary source footage.
- The GitHub Actions artifact expires after 7 days; download the MP4 to keep a copy.
- Earshot sound selection is catalogue-based. Read its output and audition the result; prompts do not guarantee an exact acoustic match.
- Full footage editing, subtitle workflows and all 19 preset implementations remain follow-on work.


## Source footage analysis

The FFprobe inspector now also uses FFmpeg filters when the matching stream exists:

- Scene-change candidates are reported as timestamps using the FFmpeg scene score threshold of 0.35. These are edit suggestions, not guaranteed semantic scene boundaries.
- Silent intervals are reported when audio stays below -35 dB for at least 0.4 seconds. Background music or room tone can affect this detector.
- The JSON report includes an `analysis` status for each detector. If FFmpeg is unavailable or a stream is absent, that detector is marked as skipped.

Run locally with:

```bash
python scripts/analyze_media.py path/to/source.mp4 --output output/media-report.json
```

The report is an assistive pre-edit analysis. It does not yet select viral moments, transcribe speech, create subtitles, or render a finished edit.


## Free local speech transcription and word-timed subtitles

The optional transcription tool uses **faster-whisper** locally. It does not upload footage to this public repository or to a third-party transcription API. The first run downloads the selected model to the machine's cache.

Install and run (CPU / Indonesian auto-detection):

```bash
python -m pip install -r requirements-whisper.txt
python scripts/transcribe_media.py path/to/video.mp4 --model base --language id --device cpu --compute-type int8
```

Outputs in `output/transcription/`:
- `transcript.json` — detected language, segment text, word timestamps and confidence.
- `subtitles-word-level.srt` — one subtitle cue per recognized word.
- `subtitles-segment-level.srt` — phrase/segment subtitles.

Use `--model small` for a possible accuracy improvement at higher CPU/RAM cost, or `--model tiny` for faster lower-accuracy drafts. Accuracy depends on recording quality, accent, music and overlapping voices; review the transcript before publishing. Word timestamps are model estimates, not guaranteed frame-perfect timing.

The transcription dependency is optional and is not installed in the lightweight media-inspection workflow. For personal footage, run it locally. Do not commit private source video to this public repository.


## Transcript-based clip candidate ranking

After transcription, rank possible 15–60 second short-form excerpts:

```bash
python scripts/rank_clips.py output/transcription/transcript.json --output output/clip-candidates.json
```

The ranking is a transparent heuristic using hook vocabulary, questions, emphasis and speech density, with up to 10 non-overlapping candidate windows. It is an editing aid, not an AI judgment of virality or emotional meaning. Review the selected excerpts and trim boundaries before rendering.


## Render a selected vertical clip with word-synced captions

After producing the transcript and clip candidates, render a selected candidate (candidate index starts at 0):

```bash
python scripts/transcribe_media.py path/to/source.mp4 --model base --language id
python scripts/rank_clips.py output/transcription/transcript.json --output output/clip-candidates.json
python scripts/render_clip.py path/to/source.mp4 --candidate 0 --style podcast --output output/final/clip-vertical.mp4
```

The renderer uses FFmpeg to trim the chosen time range, center-crop to 1080×1920, encode H.264/AAC, and burn word-timed ASS karaoke captions. Available caption treatments: `podcast`, `cinematic`, and `bold`. It requires FFmpeg with the subtitles/libass filter. The source audio is retained; this renderer does not yet add new music or Earshot effects to arbitrary source footage. It is a functional first render path, not a full nonlinear editor or intelligent face-tracking reframer.
