# Earshot integration for HyperFrame Motion Studio

Earshot is an optional command-line/Python sound-effects generator. HyperFrames remains responsible for the video composition, timeline, preview, and MP4 render. Earshot does not render the video.

## What is included in the base install

According to the Earshot project README, the base package supports sound generation on Python 3.10+ using the CPU. It does not require a GPU and does not download listening models just to generate sounds. The documented base install is approximately 350 MB installed. FFmpeg is needed for compressed output formats (MP3, OGG, M4A, WebM); WAV and FLAC can be written without it.

## Install only when needed

Check first:

```bash
python --version
ffmpeg -version
earshot --help
```

If the `earshot` command is not found, install the base package (not the `listen` or `all` extras):

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
earshot doctor
```

The first generated sound can take longer because Numba compiles its synthesis loops. Later runs should be quicker.

## Generate individual cues

Run from the HyperFrames project root. Keep output in a project-local folder and preserve the original source audio.

```bash
mkdir -p assets/audio/earshot
earshot make "a short fast cinematic whoosh, airy and not harsh" -o assets/audio/earshot/whoosh.wav
earshot make "a restrained low impact for a title reveal" -o assets/audio/earshot/title-impact.wav
earshot make "a subtle rising breath for a transition" -o assets/audio/earshot/riser.wav
earshot make "soft rain ambience, seamless loop, 12 seconds" -o assets/audio/earshot/rain.wav --dur 12
```

Earshot selects a design from its catalogue and reports the selected design, duration, peak, loudness, and whether its checks report `clean`. Read the output. If it reports a nearest match or says it does not make the requested sound, describe that limitation accurately and decide whether to try another prompt or use a properly licensed recording instead.

## Generate a small set from a JSON spec

A starter example is in `../templates/earshot-sfx.example.json`. Generate the set with:

```bash
earshot make --spec templates/earshot-sfx.example.json -o assets/audio/earshot-set
```

Inspect the resulting files and `manifest.json`; do not assume every requested cue was understood exactly.

## Timeline synchronization

1. Derive cue times from the composition's actual scene/timeline constants. Do not estimate a precise frame from a vague description.
2. Add only cues tied to meaningful on-screen events. Leave quiet moments quiet.
3. Inspect the installed HyperFrames scaffold and official skill for the current audio-track schema. Do not invent track keys, timing attributes, or CLI flags.
4. Place each WAV at its cue time; trim and fade it as needed. Keep dialogue clear and avoid clipping or abrupt tails.
5. Preview the full composition, render the MP4 locally, then use FFprobe and actual playback to verify duration, audio stream, sync, levels, and ending.

## Preset cue palette

| HyperFrame preset | Suggested restrained cue palette |
|---|---|
| Podcast Viral | short impact on selected emphasis words; subtle transition whoosh |
| Cinematic Motivation | sparse low impacts; gentle riser into a key reveal |
| Kinetic Typography | tiny ticks or whooshes on selected word transitions |
| Documentary Storytelling | understated ambience; soft transition cues |
| Advanced Motion Graphics | UI-like ticks; clean, short whooshes |
| Hand-Drawn / Stickman | light foley for visible footsteps, taps, or object movement |
| Glitch Cyberpunk | brief digital zap/glitch accents, not continuous noise |
| News Broadcast | restrained stinger and short data-transition ticks |
| 2D Character Animation | simple foley matched to visible character actions |

For all other presets, choose sounds from the scene's visible action and emotional purpose. These are art-direction suggestions, not preinstalled preset packs.

## Optional listening models

Earshot documents a `listen` extra that adds Torch, Transformers, Librosa, and listening models. Its README estimates about 1.1 GB of model download and about 2.2 GB on disk. Do not install it by default, especially in a small/free cloud workspace. Ask the user first. The base generator can still create WAV sound effects without those models; a human should listen to the results before delivery.

## Limits and licensing notes

- Earshot is an SFX generator, not a full music composer or voice generator. Do not use it as a substitute for a licensed music track or recorded narration.
- Earshot's repository states that its code is MIT-licensed and documents public-domain/CC0 source recordings for its learned sound designs. Check the current upstream licence and any individual external recording licence before commercial use; do not generalize a licence to assets sourced elsewhere.
- Repository: https://github.com/Leonxlnx/earshot
- Upstream README: https://github.com/Leonxlnx/earshot#readme
