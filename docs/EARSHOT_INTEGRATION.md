# Earshot integration

## What Earshot does

Earshot creates sound effects from text descriptions using its local CPU-based synthesis/catalogue workflow. It does **not** generate spoken narration or a full music score. Use it for individual cues such as whooshes, impacts, clicks, transitions, ambience, and UI-like accents.

Official project: https://github.com/Leonxlnx/earshot

## Install (base, CPU-only)

Use Python 3.10 or newer:

```bash
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
earshot --version
earshot doctor
```

Do not install the optional `listen` extra for basic SFX creation. That extra downloads substantial model dependencies and is unnecessary for `earshot make`.

## Generate one sound

```bash
earshot make "a short cinematic whoosh, airy, smooth attack and soft tail" -o public/sfx/whoosh.wav
```

The first sound on a fresh install may take longer because Numba compiles synthesis loops. Later calls are generally faster. WAV output does not require FFmpeg.

## Generate from the project's cue manifest

```bash
python scripts/generate_sfx.py --config config/sfx-cues.example.json
```

The adapter:
1. checks that the Earshot executable is available;
2. validates cue IDs and descriptions;
3. creates one WAV per cue;
4. captures the CLI output and exit code;
5. verifies each output file exists and is non-empty;
6. writes `public/sfx/earshot-manifest.json`.

It never overwrites an existing output unless `--overwrite` is supplied.

## Suggested cue authoring

Describe the sound itself first, then material, mood, and duration. Example cues:

- Whoosh: "a short airy cinematic whoosh for a fast title reveal"
- Impact: "a low soft cinematic impact with a short sub thump"
- Glitch: "a brief digital glitch burst with stuttering static texture"
- Pop: "a tiny clean pop for a UI card appearing"
- Riser: "a gentle synthetic rising sweep ending in a soft hit"

These are starting descriptions, not guaranteed exact sound matches. Listen to every generated WAV before using it.

## Timeline synchronization

HyperFrame scene/timeline code should read the generated manifest and place each cue at an explicit scene event/time. Do not scatter SFX on every caption. Keep dialogue intelligible and lower SFX gain when they overlap speech.

Recommended starting mix levels (adjust by listening; not hard guarantees):
- subtle UI/pop: -18 to -12 dB relative to dialogue
- whoosh/transition: -16 to -10 dB relative to dialogue
- impact: -14 to -8 dB relative to dialogue

Use fades where needed. Check peaks and listen on phone speakers/headphones.

## Output and license notes

WAV is the default to avoid an FFmpeg dependency for SFX generation. Earshot's README states its code is MIT and the sounds it renders are available for use without attribution; check the upstream license and current README again before a commercial release.

## Known limitations

- Earshot does not create speech or full-length music.
- Optional listening/model features are not part of this base integration.
- The current repository scaffold does not yet contain the original HyperFrame runtime or preset package.
- Integration is not considered complete until SFX generation is executed in a real environment and the generated audio is auditioned.
