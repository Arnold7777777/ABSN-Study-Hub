"""Render a full-length lecture video with chapter cards and original audio."""
import argparse
from pathlib import Path
import runpy
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SHARED = runpy.run_path(str(ROOT / "tools/render-mark-k-overviews.py"))
SIZE = (960, 540)
PALETTES = (
    ("#76ecd8", "#143649", "#366c91"),
    ("#ffba82", "#452338", "#9e4657"),
    ("#d8baff", "#302445", "#7356a5"),
    ("#69dfb3", "#123a39", "#2c776e"),
)
ICON_PATHS = SHARED["SYMBOLS"]


def chapters(code):
    for line in (ROOT / f"tools/mark-k-full-{code}.txt").read_text(encoding="utf8").splitlines():
        start, title, icon, cue_one, cue_two = line.split(" | ")
        yield int(start), title, icon, (cue_one, cue_two)


def emblem(draw, icon, accent, shade, tint, lift):
    cx, cy = 760, 263 + lift
    draw.ellipse((cx - 116, cy - 116, cx + 116, cy + 116), fill=shade, outline="#f2c875", width=3)
    draw.ellipse((cx - 104, cy - 104, cx + 104, cy + 104), outline=tint, width=3)
    for dx, dy in ((-94, -63), (62, -104), (105, 39), (-61, 100), (74, 87)):
        x, y = cx + dx, cy + dy
        draw.polygon(((x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)), fill="#f2c875")
    if icon == "lungs":
        draw.rounded_rectangle((cx - 6, cy - 77, cx + 6, cy + 16), radius=5, fill="#f2c875")
        for side in (-1, 1):
            points = [(6, 29), (10, -38), (22, -52), (36, -51), (54, -30), (67, 4),
                      (73, 36), (69, 56), (55, 61), (30, 53), (12, 45)]
            outline = [(cx + x * side, cy + y) for x, y in points]
            draw.polygon(outline, fill=tint)
            draw.line(outline + [outline[0]], fill=accent, width=5, joint="curve")
            for branch in ([(0, -21), (31, 12), (54, 25)], [(31, 12), (41, -7)], [(31, 12), (34, 36)]):
                draw.line([(cx + side * x, cy + y) for x, y in branch], fill="#f2c875", width=4, joint="curve")
        return
    if icon == "vial":
        draw.rounded_rectangle((cx - 27, cy - 65, cx + 27, cy + 63), 22, fill=tint, outline=accent, width=5)
        draw.rounded_rectangle((cx - 34, cy - 72, cx + 34, cy - 48), 6, fill="#f2c875")
        for dy in (-15, 4, 23):
            draw.line((cx - 21, cy + dy, cx + 7, cy + dy), fill="#f2c875", width=4)
        return
    ids = {"drop": "05", "brain": "02", "chart": "12", "monitor": "11", "pulse": "03", "handoff": "12", "heart": "07",
           "shield": "09", "crutch": "06", "cane": "04", "walker": "10",
           "sugar": "08", "ketone": "08", "fluid": "05", "syringe": "09",
           "thyroid": "01", "newborn": "10", "clock": "11", "thermometer": "04",
           "placenta": "05", "uterus": "10"}
    for path in ICON_PATHS[ids[icon]]:
        points = [(cx + (x - 40) * 1.95, cy + (y - 45) * 1.95) for x, y in path]
        if path[0] == path[-1]:
            draw.polygon(points, fill=tint)
        draw.line(points, fill=accent, width=5, joint="curve")


def slide(base, faces, chapter, step, count, lift, code):
    start, title, icon, cues = chapter
    accent, shade, tint = PALETTES[(step + int(code) - 1) % len(PALETTES)]
    frame = base.copy()
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((46, 55, 614, 474), 22, fill="#101624", outline=accent, width=2)
    draw.rounded_rectangle((66, 83, 75, 445), 4, fill=accent)
    draw.text((96, 92), f"MARK K  /  LECTURE {code}", font=faces["label"], fill=accent)
    minutes, seconds = divmod(start, 60)
    draw.text((586, 91), f"{minutes}:{seconds:02}", font=faces["label"], fill="#ffdf9d", anchor="ra")
    y = 136
    for row in SHARED["lines"](draw, title, faces["title"], 494):
        draw.text((94, y), row, font=faces["title"], fill="#fff5e1")
        y += 55
    y += 20
    for cue in cues:
        draw.ellipse((99, y + 11, 110, y + 22), fill=accent)
        for row in SHARED["lines"](draw, cue, faces["cue"], 446):
            draw.text((121, y), row, font=faces["cue"], fill="#f1f2fc")
            y += 36
        y += 15
    if y > 450:
        raise ValueError(f"Cues overflow: {title}")
    emblem(draw, icon, accent, shade, tint, lift)
    tick = min(35, 455 / count)
    for index in range(count):
        x = 100 + tick * index
        draw.rounded_rectangle((x, 441, x + tick * .7, 447), 3, fill=accent if index == step else "#687180")
    return frame


def render(args):
    work_dir = args.output.parent
    work_dir.mkdir(parents=True, exist_ok=True)
    cards = list(chapters(args.lecture))
    if cards[0][0] != 0 or any(a[0] >= b[0] for a, b in zip(cards, cards[1:])) or cards[-1][0] >= args.duration:
        raise ValueError("Chapter timestamps must start at zero and increase within the recording.")
    fonts = Path("C:/Windows/Fonts")
    font = SHARED["font"]
    faces = {
        "label": font(fonts, "consolab.ttf", 19),
        "title": font(fonts, "georgiab.ttf", 45),
        "cue": font(fonts, "segoeui.ttf", 29),
    }
    art_name = {
        "04": "mark-k-neuro.webp", "07": "mark-k-neuro.webp", "09": "mark-k-neuro.webp",
        "10": "mark-k-maternal.webp", "11": "mark-k-maternal.webp", "12": "mark-k-neuro.webp",
    }.get(args.lecture, "mark-k-cardiopulmonary.webp")
    with Image.open(ROOT / "assets/study-reviews" / art_name) as art:
        base = ImageOps.fit(art.convert("RGB"), SIZE)
    base = Image.blend(base, Image.new("RGB", SIZE, "#071221"), .32)
    stops = [card[0] for card in cards[1:]] + [args.duration]
    with tempfile.TemporaryDirectory(dir=work_dir) as temp:
        folder = Path(temp)
        manifest = []
        metadata = [";FFMETADATA1", f"title=Mark K Lecture {args.lecture} - {cards[0][1]}"]
        for index, (card, stop) in enumerate(zip(cards, stops)):
            for step, lift in enumerate((12, 5, 0)):
                frame = folder / f"slide-{index:02}-{step}.png"
                slide(base, faces, card, index, len(cards), lift, args.lecture).save(frame)
                hold = .5 if step < 2 else stop - card[0] - 1
                manifest.extend((f"file '{frame.name}'", f"duration {hold:.3f}"))
            metadata.extend(("[CHAPTER]", "TIMEBASE=1/1000", f"START={card[0] * 1000}",
                             f"END={round(stop * 1000)}", f"title={card[1]}"))
        manifest.append(f"file '{frame.name}'")
        concat = folder / "timeline.txt"
        chapters_file = folder / "chapters.txt"
        concat.write_text("\n".join(manifest) + "\n", encoding="utf8")
        chapters_file.write_text("\n".join(metadata) + "\n", encoding="utf8")
        SHARED["run"](args.ffmpeg, [
            "-y", "-f", "concat", "-safe", "0", "-i", concat, "-i", args.audio,
            "-f", "ffmetadata", "-i", chapters_file, "-map", "0:v:0", "-map", "1:a:0",
            "-map_metadata", "2", "-map_chapters", "2", "-t", str(args.duration),
            "-vf", "fps=2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
            "-g", "60", "-threads:v", "3", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "40k", "-ar", "24000",
            "-af", "aresample=96000,alimiter=limit=0.72:attack=5:release=75:level=false:latency=1,aresample=24000,volume=-3.4dB",
            "-movflags", "+faststart", args.output,
        ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lecture", choices=[f"{number:02}" for number in range(1, 13)], default="01")
    parser.add_argument("--duration", type=float, default=5541.29)
    render(parser.parse_args())
