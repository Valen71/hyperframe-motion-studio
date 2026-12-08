#!/usr/bin/env python3
"""Generate 19 short, self-contained motion-style preview MP4s from synthetic demo graphics."""
# Output is a style sampler, not a render of user footage.
from __future__ import annotations
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "config/preset-catalog.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "preset-previews"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Per-preset art direction for the preview reel. These are deliberately standalone
# motion-graphic samples; they do not pretend to be edits of user footage.
THEMES = {
"podcast-viral": ("101014","FFFFFF","FFD84A","PODCAST / VIRAL","HOOK THEM FAST","THE MOMENT THAT CHANGES EVERYTHING"),
"cinematic-motivation": ("101820","F5F0E8","D8B85A","CINEMATIC / MOTIVATION","KEEP MOVING FORWARD","YOUR STORY IS NOT OVER"),
"kinetic-typography": ("080808","FFFFFF","00F0FF","TYPE / IN MOTION","MAKE IT MOVE","WORDS WITH IMPACT"),
"documentary-storytelling": ("17211F","F1EBDD","A9C5B5","DOCUMENTARY","THE UNTOLD STORY","EVERY DETAIL HAS A MEANING"),
"advanced-motion-graphics": ("090E18","F8FAFF","B7F34A","MOTION / SYSTEMS","DESIGN THE FUTURE","FORM FOLLOWS FEELING"),
"hand-drawn-stickman": ("F7F1E5","292929","E35D4F","HAND DRAWN","ONE SMALL STEP","CAN CHANGE YOUR WHOLE PATH"),
"velocity-edit": ("090B12","FFFFFF","00B8FF","VELOCITY / EDIT","FEEL THE SPEED","CUT ON THE BEAT"),
"glitch-cyberpunk": ("080717","FFFFFF","00F5FF","GLITCH / CYBERPUNK","BREAK THE STATIC","CREATE YOUR OWN FREQUENCY"),
"3d-parallax": ("111827","F4F0E8","D7B56D","DEPTH / PARALLAX","LOOK BEYOND","A NEW DIMENSION OF STORY"),
"whiteboard-explainer": ("F8F8F4","20242A","3489C9","WHITEBOARD","LET'S MAKE IT SIMPLE","ONE IDEA AT A TIME"),
"anime-inspired": ("170C22","FFFFFF","FF4D9D","ANIME / INSPIRED","RISE ABOVE","YOUR NEXT CHAPTER STARTS NOW"),
"news-broadcast": ("101B2D","FFFFFF","F04B4B","NEWS / LIVE","THE LATEST UPDATE","HERE IS WHAT YOU NEED TO KNOW"),
"infographic-animation": ("071C1C","F3FFFA","23D6AE","INFOGRAPHIC","SEE THE BIG PICTURE","DATA TELLS A STORY"),
"comic-book": ("180B0B","FFFFFF","FFD23F","COMIC / IMPACT","POW! MAKE IT COUNT","BIGGER IDEAS. BOLDER MOVES."),
"luxury-editorial": ("15130F","F2E9D8","C8A96A","LUXURY / EDITORIAL","LESS, BUT BETTER","TIMELESS BY DESIGN"),
"vintage-film": ("30241C","F2E4C8","C88955","VINTAGE / FILM","A MOMENT IN TIME","SOME STORIES NEVER FADE"),
"vlog-cinematic": ("102027","FFFFFF","78D7D0","VLOG / CINEMATIC","LIFE IN MOTION","CAPTURE WHAT MATTERS"),
"music-visualizer": ("100B20","FFFFFF","C18BFF","AUDIO / VISUALIZER","FEEL THE FREQUENCY","LET THE RHYTHM SPEAK"),
"2d-character-animation": ("111A2C","FFFFFF","FFB45E","2D / CHARACTER","MEET THE MOMENT","EVERY HERO STARTS SOMEWHERE"),
}

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")

def render(preset: dict) -> Path:
    pid = preset["id"]
    bg, fg, accent, kicker, title, sub = THEMES[pid]
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / f"{pid}.mp4"
    # The moving accent bar, pulsing frame and staggered text give each preview motion.
    # Palette, typographic scale, framing and title treatment are unique per preset.
    size = 64 if preset["caption"]["size"] >= 80 else 54
    title_font = FONT if preset["caption"].get("bold", 1) else FONT_REG
    filters = [
        f"drawbox=x='0':y='0':w='iw':h='ih':color=0x{bg}:t=fill",
        f"drawbox=x='35':y='150':w='470':h='650':color=0x{accent}@0.12:t=fill",
        f"drawbox=x='35':y='150':w='470':h='650':color=0x{accent}@0.9:t=4",
        f"drawbox=x='35':y='150+mod(t*180,570)':w='470':h='8':color=0x{accent}:t=fill",
        f"drawtext=fontfile='{FONT}':text='{esc(kicker)}':fontcolor=0x{accent}:fontsize=20:x=55:y=205:alpha='min(1,t*2)'",
        f"drawtext=fontfile='{title_font}':text='{esc(title)}':fontcolor=0x{fg}:fontsize={size}:line_spacing=10:x=55:y='350+18*sin(t*2)':alpha='min(1,max(0,(t-0.35)*2))':box=0",
        f"drawtext=fontfile='{FONT_REG}':text='{esc(sub)}':fontcolor=0x{fg}:fontsize=22:x=55:y=620:alpha='min(1,max(0,(t-1.1)*2))'",
        f"drawtext=fontfile='{FONT}':text='{esc(preset['name'].upper())}':fontcolor=0x{accent}:fontsize=16:x=55:y=835",
        f"drawtext=fontfile='{FONT_REG}':text='PREVIEW  /  01':fontcolor=0x{fg}@0.7:fontsize=14:x=360:y=835",
        "format=yuv420p"
    ]
    cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i",f"color=c=black:s=540x960:r=24:d=5",
           "-vf", ",".join(filters), "-an","-c:v","libx264","-preset","veryfast","-crf","22","-movflags","+faststart",str(dest)]
    subprocess.run(cmd, check=True)
    if not dest.is_file() or dest.stat().st_size < 10000:
        raise RuntimeError(f"Preview render missing or too small: {dest}")
    probe = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(dest)],
                           check=True,capture_output=True,text=True)
    if float(probe.stdout.strip()) < 4.9:
        raise RuntimeError(f"Preview duration check failed: {dest}")
    return dest

def main():
    missing = set(THEMES) - {p["id"] for p in CATALOG["presets"]}
    if missing:
        raise SystemExit(f"Missing theme(s): {sorted(missing)}")
    for index, preset in enumerate(CATALOG["presets"], 1):
        path = render(preset)
        print(f"[{index:02}/19] {preset['name']}: {path.name} ({path.stat().st_size} bytes)")
    print(f"PASS: rendered {len(CATALOG['presets'])} individual preview MP4s in {OUT}")

if __name__ == "__main__":
    main()
