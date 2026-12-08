#!/usr/bin/env python3
"""Render distinct, original motion-graphic concept previews for the 19 HyperFrame presets.

These are synthetic design studies (not edits of user footage). Each preset has its own
composition/motion treatment; the renderer intentionally avoids claiming unavailable
footage-based or audio-reactive effects.
"""
from __future__ import annotations
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "config/preset-catalog.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "preset-previews"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# bg, fg, accent, kicker, title, subtitle
THEMES = {
"podcast-viral": ("101014","FFFFFF","FFD84A","PODCAST / VIRAL","WAIT—LISTEN TO THIS","THE ONE SENTENCE THAT CHANGES EVERYTHING"),
"cinematic-motivation": ("101820","F5F0E8","D8B85A","A CINEMATIC STORY","KEEP MOVING FORWARD","YOUR STORY IS NOT OVER"),
"kinetic-typography": ("080808","FFFFFF","00F0FF","TYPE IN MOTION","MAKE IT MOVE","WORDS WITH IMPACT"),
"documentary-storytelling": ("17211F","F1EBDD","A9C5B5","FIELD NOTES  /  014","THE UNTOLD STORY","EVERY DETAIL HAS A MEANING"),
"advanced-motion-graphics": ("090E18","F8FAFF","B7F34A","MOTION SYSTEM  /  01","DESIGN THE FUTURE","FORM FOLLOWS FEELING"),
"hand-drawn-stickman": ("F7F1E5","292929","E35D4F","A SMALL DRAWN STORY","ONE SMALL STEP","CAN CHANGE YOUR WHOLE PATH"),
"velocity-edit": ("090B12","FFFFFF","00B8FF","SPEED / IMPACT","FEEL THE SPEED","CUT ON THE BEAT"),
"glitch-cyberpunk": ("080717","FFFFFF","00F5FF","SIGNAL LOST  /  2089","BREAK THE STATIC","CREATE YOUR OWN FREQUENCY"),
"3d-parallax": ("111827","F4F0E8","D7B56D","DEPTH STUDY  /  03","LOOK BEYOND","A NEW DIMENSION OF STORY"),
"whiteboard-explainer": ("F8F8F4","20242A","3489C9","LET'S BREAK IT DOWN","ONE IDEA AT A TIME","SIMPLE IDEAS. CLEAR ANSWERS."),
"anime-inspired": ("170C22","FFFFFF","FF4D9D","THE NEXT CHAPTER","RISE ABOVE","YOUR NEXT CHAPTER STARTS NOW"),
"news-broadcast": ("101B2D","FFFFFF","F04B4B","HFM NEWS  /  LIVE","THE LATEST UPDATE","HERE IS WHAT YOU NEED TO KNOW"),
"infographic-animation": ("071C1C","F3FFFA","23D6AE","THE NUMBERS","SEE THE BIG PICTURE","DATA TELLS A STORY"),
"comic-book": ("180B0B","FFFFFF","FFD23F","ISSUE  /  001","POW! MAKE IT COUNT","BIGGER IDEAS. BOLDER MOVES."),
"luxury-editorial": ("15130F","F2E9D8","C8A96A","THE EDIT  /  NO. 08","LESS, BUT BETTER","TIMELESS BY DESIGN"),
"vintage-film": ("30241C","F2E4C8","C88955","HOME MOVIE  /  1978","A MOMENT IN TIME","SOME STORIES NEVER FADE"),
"vlog-cinematic": ("102027","FFFFFF","78D7D0","DAY IN MOTION  /  09:41","LIFE IN MOTION","CAPTURE WHAT MATTERS"),
"music-visualizer": ("100B20","FFFFFF","C18BFF","SOUND / VISUAL STUDY","FEEL THE FREQUENCY","LET THE RHYTHM SPEAK"),
"2d-character-animation": ("111A2C","FFFFFF","FFB45E","CHARACTER STUDY  /  01","MEET THE MOMENT","EVERY HERO STARTS SOMEWHERE"),
}

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%").replace(",", "\\,")

def drawtext(text: str, font: str, size: int, color: str, x: str, y: str, extra: str = "") -> str:
    return f"drawtext=fontfile='{font}':text='{esc(text)}':fontcolor=0x{color}:fontsize={size}:x='{x}':y='{y}'{extra}"

def style_layers(pid: str, accent: str, fg: str) -> list[str]:
    """Distinct per-preset scene grammar: shape, framing and motion, not just palette."""
    a, w = f"0x{accent}", f"0x{fg}"
    if pid == "podcast-viral":
        return [f"drawbox=x=24:y=330:w=492:h=300:color=0x{accent}:t=fill",
                f"drawbox=x=34:y=340:w=472:h=280:color=0x101014:t=fill",
                drawtext("WAIT—",BOLD,102,accent,"(w-text_w)/2","390+8*sin(t*12)"),
                drawtext("LISTEN TO THIS",BOLD,36,fg,"(w-text_w)/2","520")]
    if pid == "cinematic-motivation":
        return ["drawbox=x=0:y=0:w=iw:h=170:color=black@0.72:t=fill","drawbox=x=0:y=790:w=iw:h=170:color=black@0.72:t=fill",
                "drawbox=x=70:y=700:w=400:h=2:color=0xD8B85A:t=fill",
                drawtext("CHAPTER 01",REG,18,accent,"70","730")]
    if pid == "kinetic-typography":
        return [drawtext("MOVE",BOLD,150,accent,"(w-text_w)/2","210+70*sin(t*3)"),
                drawtext("THE",BOLD,92,fg,"(w-text_w)/2","430"),
                drawtext("WORDS",BOLD,130,fg,"(w-text_w)/2","530-50*sin(t*3)")]
    if pid == "documentary-storytelling":
        return ["drawbox=x=35:y=160:w=470:h=1:color=0xA9C5B5:t=fill","drawbox=x=35:y=760:w=470:h=1:color=0xA9C5B5:t=fill",
                drawbox_text("REC  ●",35,185,accent,18), drawbox_text("ARCHIVE / 2026",35,790,fg,16),
                "drawbox=x='35+mod(t*90,430)':y=810:w=70:h=3:color=0xA9C5B5:t=fill"]
    if pid == "advanced-motion-graphics":
        return ["drawbox=x='220+90*sin(t)':y='300+90*cos(t)':w=100:h=100:color=0xB7F34A@0.75:t=fill",
                "drawbox=x='90+60*cos(t*1.4)':y='480+80*sin(t)':w=340:h=4:color=white@0.8:t=fill",
                "drawbox=x=65:y=220:w=410:h=500:color=0xB7F34A@0.55:t=3"]
    if pid == "hand-drawn-stickman":
        return ["drawbox=x=0:y=0:w=iw:h=ih:color=0xF7F1E5:t=fill",
                "drawbox=x=245:y='310+18*sin(t*3)':w=8:h=110:color=0x292929:t=fill",
                "drawbox=x=190:y='430+18*sin(t*3)':w=120:h=8:color=0x292929:t=fill",
                "drawbox=x=245:y=420:w=8:h=125:color=0x292929:t=fill",
                "drawbox=x=185:y=535:w=8:h=100:color=0x292929:t=fill",
                "drawbox=x=305:y=535:w=8:h=100:color=0x292929:t=fill",
                "drawbox=x=220:y='265+18*sin(t*3)':w=58:h=58:color=0x292929:t=fill"]
    if pid == "velocity-edit":
        return ["drawbox=x='-540+mod(t*900,1080)':y=0:w=250:h=960:color=0x00B8FF@0.25:t=fill",
                "drawbox=x=0:y=300:w=iw:h=8:color=white@0.8:t=fill",
                drawtext("/// FAST",BOLD,42,accent,"40","220+mod(t*220,500)"),
                "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.08:t=8:enable='between(mod(t,1),0,0.08)'"]
    if pid == "glitch-cyberpunk":
        return ["drawbox=x='mod(t*500,540)':y=270:w=iw:h=5:color=0x00F5FF@0.7:t=fill",
                "drawbox=x=0:y=480:w=iw:h=22:color=0xFF2B9D@0.25:t=fill",
                drawtext("SYSTEM FAILURE",BOLD,26,"FF2B9D","40","700+8*sin(t*35)"),
                "drawbox=x=40:y=250:w=460:h=460:color=0x00F5FF@0.5:t=2"]
    if pid == "3d-parallax":
        return ["drawbox=x='80+30*sin(t)':y='220+25*cos(t)':w=380:h=480:color=0xD7B56D@0.18:t=fill",
                "drawbox=x='110+45*sin(t)':y='250+35*cos(t)':w=320:h=420:color=0xD7B56D@0.3:t=fill",
                "drawbox=x='145+60*sin(t)':y='285+45*cos(t)':w=250:h=350:color=0x111827:t=fill",
                drawtext("DEPTH  /  03",REG,20,accent,"165","680")]
    if pid == "whiteboard-explainer":
        return ["drawbox=x=45:y=180:w=450:h=600:color=0x20242A@0.12:t=3",
                "drawbox=x=125:y=320:w=290:h=3:color=0x3489C9:t=fill",
                "drawbox=x=125:y=320:w=3:h=210:color=0x3489C9:t=fill",
                "drawbox=x=125:y=527:w=290:h=3:color=0x3489C9:t=fill",
                "drawbox=x=412:y=320:w=3:h=210:color=0x3489C9:t=fill",
                drawtext("1  →  2  →  3",BOLD,32,"3489C9","(w-text_w)/2","580")]
    if pid == "anime-inspired":
        return ["drawbox=x=0:y='250+120*sin(t*2)':w=iw:h=8:color=0xFF4D9D@0.8:t=fill",
                "drawbox=x=0:y='620-100*sin(t*2)':w=iw:h=5:color=white@0.8:t=fill",
                drawtext("覚醒",BOLD,92,accent,"(w-text_w)/2","240+30*sin(t*4)"),
                "drawbox=x=45:y=180:w=450:h=600:color=0xFF4D9D@0.5:t=4"]
    if pid == "news-broadcast":
        return ["drawbox=x=0:y=690:w=iw:h=120:color=0xF04B4B:t=fill",
                "drawbox=x=0:y=810:w=iw:h=75:color=0x071426:t=fill",
                drawtext("BREAKING",BOLD,34,"FFFFFF","28","725"),
                drawtext("HYPERFRAME  /  NEWS DESK",BOLD,18,"FFFFFF","28","835"),
                "drawbox=x='mod(t*180,700)-160':y=900:w=160:h=5:color=0xF04B4B:t=fill"]
    if pid == "infographic-animation":
        return ["drawbox=x=90:y=570:w=70:h='-220+220*t/5':color=0x23D6AE:t=fill",
                "drawbox=x=205:y=570:w=70:h='-360+360*t/5':color=0x23D6AE:t=fill",
                "drawbox=x=320:y=570:w=70:h='-290+290*t/5':color=0x23D6AE:t=fill",
                drawtext("42%   68%   91%",BOLD,25,fg,"65","620"),
                drawtext("GROWTH / DATA",REG,18,accent,"(w-text_w)/2","690")]
    if pid == "comic-book":
        return ["drawbox=x=35:y=190:w=470:h=470:color=0xFFD23F:t=fill",
                "drawbox=x=45:y=200:w=450:h=450:color=0x180B0B:t=fill",
                "drawbox=x=35:y=690:w=470:h=100:color=0xFFD23F:t=fill",
                drawtext("POW!",BOLD,112,accent,"(w-text_w)/2","330+15*sin(t*8)"),
                drawtext("!!!",BOLD,70,fg,"(w-text_w)/2","510")]
    if pid == "luxury-editorial":
        return ["drawbox=x=50:y=180:w=440:h=600:color=0xC8A96A@0.75:t=1",
                drawbox_text("EST. MMXXVI",50,210,accent,16),
                drawtext("L",REG,260,accent,"(w-text_w)/2","260+8*sin(t)"),
                drawbox_text("THE QUIET COLLECTION",50,730,fg,15)]
    if pid == "vintage-film":
        return ["noise=alls=18:allf=t+u",
                "drawbox=x=0:y=0:w=iw:h=ih:color=0xC88955@0.12:t=fill",
                "drawbox=x=18:y=18:w=504:h=924:color=0xE9D8B8@0.5:t=2",
                drawtext("KODAK  /  SUPER 8",BOLD,17,fg,"35","70"),
                "drawbox=x=25:y='mod(t*190,900)':w=8:h=18:color=0xE9D8B8@0.7:t=fill"]
    if pid == "vlog-cinematic":
        return ["drawbox=x=0:y=0:w=iw:h=160:color=black@0.55:t=fill",
                "drawbox=x=0:y=800:w=iw:h=160:color=black@0.55:t=fill",
                drawtext("09:41 AM",BOLD,24,accent,"35","70"),
                drawtext("SUNDAY / CITY DIARY",REG,18,fg,"35","840")]
    if pid == "music-visualizer":
        bars=[]
        for i in range(18):
            x=25+i*28
            bars.append(f"drawbox=x={x}:y='480-({70+i%5*18})*abs(sin(t*{2+i%4} + {i}))':w=15:h='{70+i%5*18}*abs(sin(t*{2+i%4} + {i}))':color=0xC18BFF:t=fill")
        return bars+[ "drawbox=x=0:y=480:w=iw:h=2:color=white@0.5:t=fill",
                      drawtext("AUDIO  /  VISUAL",BOLD,20,accent,"(w-text_w)/2","650")]
    if pid == "2d-character-animation":
        return ["drawbox=x='220+70*sin(t*2)':y=300:w=100:h=100:color=0xFFB45E:t=fill",
                "drawbox=x='265+70*sin(t*2)':y=400:w=10:h=150:color=0xFFB45E:t=fill",
                "drawbox=x='195+70*sin(t*2)':y=445:w=150:h=10:color=0xFFB45E:t=fill",
                "drawbox=x='225+70*sin(t*2)':y=545:w=10:h=130:color=0xFFB45E:t=fill",
                "drawbox=x='305+70*sin(t*2)':y=545:w=10:h=130:color=0xFFB45E:t=fill",
                drawtext("HELLO!",BOLD,38,fg,"(w-text_w)/2","720")]
    return []

def drawbox_text(text: str, x: int, y: int, color: str, size: int) -> str:
    return drawtext(text,REG,size,color,str(x),str(y))

def render(preset: dict) -> Path:
    pid=preset["id"]
    bg,fg,accent,kicker,title,sub=THEMES[pid]
    OUT.mkdir(parents=True,exist_ok=True)
    dest=OUT/f"{pid}.mp4"
    filters=[f"drawbox=x=0:y=0:w=iw:h=ih:color=0x{bg}:t=fill"]
    filters.extend(style_layers(pid,accent,fg))
    # Stable footer identifies the preset while leaving its visual language distinct.
    filters.append(drawtext(preset["name"].upper(),BOLD,15,accent,"28","920"))
    filters.append("format=yuv420p")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","color=c=black:s=540x960:r=24:d=5",
         "-vf",",".join(filters),"-an","-c:v","libx264","-preset","veryfast","-crf","22","-movflags","+faststart",str(dest)]
    subprocess.run(cmd,check=True)
    if not dest.is_file() or dest.stat().st_size<10000: raise RuntimeError(f"Missing/undersized render: {dest}")
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(dest)],check=True,capture_output=True,text=True)
    if float(probe.stdout.strip())<4.9: raise RuntimeError(f"Duration check failed: {dest}")
    return dest

def main():
    ids={p["id"] for p in CATALOG["presets"]}
    if ids != set(THEMES): raise SystemExit(f"Catalog/theme mismatch: {ids ^ set(THEMES)}")
    for i,p in enumerate(CATALOG["presets"],1):
        path=render(p); print(f"[{i:02}/19] {p['name']}: {path.stat().st_size} bytes")
    print("PASS: 19 distinct composition previews rendered and duration-checked.")

if __name__=="__main__": main()
