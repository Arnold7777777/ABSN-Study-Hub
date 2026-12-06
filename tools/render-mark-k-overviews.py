"""Render short Mark K video overviews from authorized, locally available audio."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import runpy
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
GUIDE = runpy.run_path(str(ROOT / "tools/build-mark-k.py"))
SIZE = (960, 540)
FPS = 15
NOTES = GUIDE["load_notes"]()
COLORS = GUIDE["THEMES"]
ART = ROOT / "assets/study-reviews/medical-klimt.webp"
AUDIO_FILTER = (
    "highpass=f=85,lowpass=f=7000,afftdn=nr=9:nf=-46:tn=1:ad=0.7,"
    "equalizer=f=245:t=o:w=1:g=-2,equalizer=f=2500:t=o:w=1:g=1.5,"
    "loudnorm=I=-18:TP=-1.5:LRA=9"
)


def rows():
    selected = {}
    for line in (ROOT / "tools/mark-k-excerpts.txt").read_text(encoding="utf8").splitlines():
        if line.strip():
            code, start, stop, title, *bullets = line.split(" | ")
            start, stop = float(start), float(stop)
            if not 5 <= stop - start <= 55 or not bullets or code not in NOTES:
                raise ValueError(line)
            selected.setdefault(code, []).append((start, stop, title, bullets))
    if selected.keys() != NOTES.keys():
        raise ValueError("Need audio excerpts for all 12 lectures.")
    return selected


def font(directory, name, size):
    return ImageFont.truetype(str(directory / name), size)


def lines(draw, text, face, width):
    result = [""]
    for word in text.split():
        trial = f"{result[-1]} {word}".strip()
        if result[-1] and draw.textlength(trial, font=face) > width:
            result.append(word)
        else:
            result[-1] = trial
    return result


SYMBOLS = {
    "01": [[(30, 9), (30, 29), (18, 38), (11, 60), (14, 76), (31, 75), (39, 65), (39, 35)],
           [(50, 9), (50, 29), (62, 38), (69, 60), (66, 76), (49, 75), (41, 65), (41, 35)]],
    "02": [[(27, 68), (28, 57), (39, 50), (40, 37), (49, 35), (53, 26), (51, 16), (40, 11),
            (27, 13), (16, 24), (18, 38)], [(23, 72), (31, 78), (39, 74), (42, 66)]],
    "03": [[(6, 47), (21, 47), (28, 35), (37, 61), (46, 18), (57, 60), (64, 47), (77, 47)]],
    "04": [[(20, 24), (28, 14), (50, 14), (56, 23), (56, 68), (63, 77)], [(26, 33), (56, 33)]],
    "05": [[(40, 8), (24, 31), (15, 50), (19, 65), (32, 75), (48, 75), (61, 65), (65, 50), (56, 31), (40, 8)],
           [(23, 55), (27, 63), (36, 67)]],
    "06": [[(13, 67), (65, 16)], [(46, 49), (49, 61), (60, 62), (69, 51), (69, 39), (58, 29), (46, 30)]],
    "07": [[(39, 36), (24, 21), (15, 21), (9, 35), (14, 57), (24, 64), (39, 48),
            (54, 64), (65, 57), (70, 35), (64, 21), (54, 21), (39, 36)]],
    "08": [[(18, 10), (62, 10), (57, 20), (57, 65), (51, 75), (29, 75), (23, 65), (23, 20), (18, 10)],
           [(25, 48), (55, 48)], [(32, 59), (43, 59)]],
    "09": [[(22, 51), (44, 24), (57, 24), (67, 33), (68, 46), (46, 72), (33, 75), (23, 67), (22, 51)],
           [(30, 42), (58, 65)]],
    "10": [[(18, 22), (25, 43), (38, 56), (42, 74), (49, 74), (53, 55), (63, 43), (70, 22)],
           [(18, 22), (29, 17), (40, 25), (53, 17), (70, 22)]],
    "11": [[(10, 20), (71, 20), (71, 65), (10, 65), (10, 20)],
           [(16, 46), (27, 46), (36, 31), (43, 55), (52, 41), (63, 41)]],
    "12": [[(18, 16), (65, 16), (65, 74), (18, 74), (18, 16)], [(26, 34), (32, 41), (39, 26)], [(43, 34), (57, 34)],
           [(26, 55), (32, 62), (39, 47)], [(43, 55), (57, 55)]],
}


def motif(draw, code, color, bottom):
    # Original topic glyph below the notes, scaled to fit the available space.
    scale = min(0.95, max(0.43, (442 - bottom) / 85))
    width = 80 * scale
    x = 850 - width
    y = 428 - width
    for path in SYMBOLS[code]:
        draw.line([(x + a * scale, y + b * scale) for a, b in path], fill=color,
                  width=max(2, round(4 * scale)), joint="curve")


def frame(code, shot, size, fonts, step, total):
    start, _, title, bullets = shot
    colour = COLORS[NOTES[code]["theme"]]
    with Image.open(ART) as art:
        base = ImageOps.fit(art.convert("RGB"), size, centering=(0.54, 0.48))
    overlay = Image.new("RGBA", size, (6, 11, 24, 160))
    base = Image.alpha_composite(base.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle((48, 47, 912, 493), radius=23, fill="#0d182c", outline=colour, width=2)
    draw.line((81, 77, 879, 77), fill=colour, width=3)
    draw.text((81, 99), f"MARK K   /   LECTURE {int(code)}", font=fonts["tag"], fill=colour)
    minutes, seconds = divmod(round(start), 60)
    draw.text((876, 99), f"AUDIO {minutes}:{seconds:02}", anchor="ra", font=fonts["tag"], fill="#e5ddcb")
    y = 146
    for title_line in lines(draw, title, fonts["head"], 789):
        draw.text((81, y), title_line, font=fonts["head"], fill="#fff5e5")
        y += 54
    y += 16
    for bullet in bullets:
        draw.ellipse((87, y + 12, 100, y + 25), fill=colour)
        for text in lines(draw, bullet, fonts["body"], 740):
            draw.text((118, y), text, font=fonts["body"], fill="#f4f3fb")
            y += 41
        y += 15
    if y > 447:
        raise ValueError(f"Title or bullets overflow lecture {code}: {title}")
    if y <= 399:
        motif(draw, code, colour, y)
    for n in range(total):
        x = 83 + 34 * n
        draw.rounded_rectangle((x, 454, x+25, 460), radius=3, fill=colour if n == step else "#5a6274")
    draw.text((875, 443), "STUDY HUB  /  NCLEX", font=fonts["tag"], anchor="ra", fill="#d7dcea")
    return base.convert("RGB")


def run(ffmpeg, args):
    result = subprocess.run([str(ffmpeg), "-hide_banner", "-nostdin", *map(str, args)],
                            capture_output=True, text=True, encoding="utf8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2200:])
    return result.stderr


def encode(job):
    code, excerpts, args, fonts = job
    source = (args.audio / f"{code}.mp3").resolve(strict=True)
    output = (args.output / f"lecture-{code}.mp4").resolve()
    with tempfile.TemporaryDirectory(dir=args.output) as working:
        work = Path(working)
        clips = []
        for i, shot in enumerate(excerpts):
            start, end, *_ = shot
            duration = end-start
            image = work / f"slide-{i}.png"
            frame(code, shot, SIZE, fonts, i, len(excerpts)).save(image)
            part = work / f"part-{i}.mp4"
            filters = (f"zoompan=z='min(1+on*0.000075,1.022)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
                       f"d=1:s={SIZE[0]}x{SIZE[1]}:fps={FPS},fade=t=in:d=0.18,fade=t=out:st={duration-0.18:.3f}:d=0.18")
            audio = AUDIO_FILTER + f",afade=t=in:d=0.15,afade=t=out:st={duration-0.18:.3f}:d=0.18"
            run(args.ffmpeg, ["-v","error","-y","-loop","1","-framerate",FPS,"-i",image,"-ss",start,"-i",source,
                  "-t",f"{duration:.3f}","-map","0:v:0","-map","1:a:0","-vf",filters,"-af",audio,
                  "-filter_threads","1","-c:v","libx264","-threads","2","-preset","fast","-crf","24","-pix_fmt","yuv420p",
                  "-c:a","aac","-b:a","72k","-ar","44100","-ac","1",part])
            clips.append(part)
        concat = work / "manifest.txt"
        concat.write_text("".join(f"file '{item.name}'\n" for item in clips),encoding="ascii")
        staging = work / "preview.mp4"
        run(args.ffmpeg, ["-v","error","-y","-f","concat","-safe","1","-i",concat,"-c","copy","-movflags","+faststart",staging])
        checked = run(args.ffmpeg, ["-i",staging,"-vn","-af","ebur128=peak=true","-f","null","-"])
        clock = re.search(r"Duration: (\d+):(\d+):([\d.]+)",checked)
        runtime = sum(float(t)*unit for t,unit in zip(clock.groups(),(3600,60,1)))
        peak = float(re.findall(r"Peak:\s+(-?\d+(?:\.\d+)?) dBFS",checked)[-1])
        loudness = float(re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS",checked)[-1])
        expected = sum(end-start for start,end,*_ in excerpts)
        if abs(runtime-expected)>0.9 or peak>=-0.6 or abs(loudness+18)>2.5:
            raise ValueError(f"{code}: {runtime=} {expected=} {peak=} {loudness=}")
        run(args.ffmpeg, ["-v","error","-i",staging,"-map","0:v","-f","null","-"])
        staging.replace(output)
    return f"{code}: {runtime:.1f}s, {loudness:.1f} LUFS, {peak:.1f} dBTP, {output.stat().st_size} bytes"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio",type=Path,required=True,help="Directory containing 01.mp3 through 12.mp3.")
    parser.add_argument("--ffmpeg",type=Path,required=True)
    parser.add_argument("--fonts",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=ROOT/"mark-k/media")
    parser.add_argument("--only",nargs="+")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    fonts = {key:font(args.fonts,name,size) for key,name,size in
             (("head","georgia.ttf",48),("body","segoeui.ttf",30),("tag","consola.ttf",20))}
    jobs = [(code, excerpts, args, fonts) for code,excerpts in rows().items()
            if args.only is None or code in args.only]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for report in pool.map(encode,jobs):
            print(report,flush=True)


if __name__ == "__main__":
    main()
