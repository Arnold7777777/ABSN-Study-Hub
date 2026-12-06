"""Clinical emblems and display palettes for the Mark K cue cards."""

GOLD = "#f1c76b"
TILE_COLORS = ("#8ee9df", "#f4bc83", "#ccacff", "#a8dc8e")
ICONS = {
    "drop": '<path d="M48 13C34 33 22 46 22 60a26 26 0 0 0 52 0c0-14-12-27-26-47Z"/><path d="M32 62c1 7 5 11 12 14" fill="none"/>',
    "lungs": '<path d="M45 44V12m6 32V12M45 44 34 54m17-10 11 10" fill="none"/><path d="M40 35C28 24 14 43 12 63c-3 17 4 22 13 20l15-5V35Zm16 0c12-11 26 8 28 28 3 17-4 22-13 20l-15-5V35Z"/>',
    "vial": '<path d="M32 14h32v12H32zm5 12v49q0 9 11 9t11-9V26Z"/><path d="M37 54h22m-22 9h12" fill="none"/>',
    "pulse": '<rect x="9" y="20" width="78" height="56" rx="11"/><path d="M16 49h13l6-12 10 25 10-34 9 21h16" fill="none"/>',
    "brain": '<path d="M48 23c-15-21-37-6-34 8C2 39 9 56 17 58c-2 16 17 25 31 14 14 11 33 2 31-14 8-2 15-19 3-27 3-14-19-29-34-8Z"/><path d="M48 23v49M24 34q19-8 14 8M58 42q-5-16 14-8M23 58q15-2 14 10m22 0q-1-12 14-10" fill="none"/>',
    "heart": '<path d="M48 81 13 50C-5 31 20 11 35 24l13 11 13-11c15-13 40 7 22 26Z"/><path d="M19 47h14l7-12 9 24 7-12h21" fill="none"/>',
    "shock": '<path d="M53 10 24 54h23l-7 32 34-49H51Z"/><path d="m14 25 12 7m46 30 11 6m-1-48-11 8" fill="none"/>',
    "chart": '<path d="M26 18h44a6 6 0 0 1 6 6v56H20V24a6 6 0 0 1 6-6Z"/><path d="M38 14h20v10H38zM30 42l5 5 8-10m7 6h14M30 60l5 5 8-10m7 6h14" fill="none"/>',
    "cane": '<path d="M53 85V27c0-18-26-18-26 0m14 58h23" fill="none" stroke-width="7"/>',
    "crutch": '<path d="M28 15h32L48 56v27m-4-27L34 21m3 16h17m-15 46h17" fill="none" stroke-width="5"/>',
    "walker": '<path d="M17 81 25 27h46l8 54m-44 0 3-54m20 54-3-54M23 47h50m-54 10h15m28 0h15" fill="none" stroke-width="5"/>',
    "ketone": '<path d="m48 19 24 14v29L48 77 24 62V33Z"/><circle cx="48" cy="48" r="9" fill="none"/><path d="M48 19V9m24 53 10 7M24 62l-10 7" fill="none"/>',
    "fluid": '<path d="M28 18h40v45q0 13-15 13H43q-15 0-15-13Z"/><path d="M39 18v-7h18v7M33 45q10-8 16 0t14 0M48 76v11m6-56h8m-8 6h8" fill="none"/>',
    "shield": '<path d="m48 13 26 12v24q-2 18-26 33-24-15-26-33V25Z"/><path d="M36 48h24M48 36v24" fill="none"/>',
    "syringe": '<path d="m35 57 25-25 12 12-25 25Zm22-30 11 11m-3-18 14 14M36 59 18 77m20-24 8 8m-1-18 8 8" fill="none" stroke-width="5"/>',
    "kidney": '<path d="M45 19c-16-12-37 4-35 25 2 18 14 33 29 29 10-3 5-13-1-18-7-7 2-15 8-20 6 5 15 13 8 20-6 5-11 15-1 18 15 4 27-11 29-29C84 23 63 7 47 19Z"/><path d="M46 38v36m4-36v36" fill="none"/>',
    "thyroid": '<path d="M47 42 33 26c-5-7-16-7-18 6-2 14 2 33 12 37 10 4 17-9 20-13 3 4 10 17 20 13 10-4 14-23 12-37-2-13-13-13-18-6Z"/><path d="M47 22v18m0 16v14" fill="none"/>',
    "thermometer": '<path d="M42 58V23a7 7 0 0 1 14 0v35a15 15 0 1 1-14 0Z"/><path d="M49 39v29m13-37h9m-9 10h9m-9 10h9" fill="none"/>',
    "sugar": '<path d="m48 16 27 16v29L48 78 21 61V32Z"/><path d="M21 32l27 16 27-16M48 48v30" fill="none"/>',
    "cell": '<circle cx="48" cy="48" r="32"/><path d="M29 45c-4-11 12-18 18-8 4-14 24-8 22 4 11 6 2 24-10 20-9 12-26 3-22-7Z"/><path d="M23 55h3m44 8h3m-48-30h3" fill="none"/>',
    "uterus": '<path d="M31 37Q18 19 10 33m55 4Q78 19 86 33M30 34q18-10 36 0v16q-2 16-14 21v10h-8V71Q32 66 30 50Z"/><circle cx="10" cy="33" r="5"/><circle cx="86" cy="33" r="5"/>',
    "placenta": '<path d="M13 46C9 15 42 11 64 19c20 7 25 24 14 39-10 14-36 14-52 5-7-4-11-10-13-17Z"/><path d="M53 41c0 17 12 19 9 31-2 7-11 7-17 13M53 41 28 31m25 10-19 15m19-15 18-14m-18 14 20 13" fill="none"/>',
    "newborn": '<circle cx="48" cy="27" r="13"/><path d="M20 47 48 37l28 10-6 27q-22 19-44 0Z"/><path d="m23 50 43 27m9-26L34 82" fill="none"/>',
    "clock": '<circle cx="48" cy="48" r="31"/><path d="M48 26v22l16 11M48 18v5m0 50v5M17 48h5m52 0h5" fill="none"/>',
    "monitor": '<rect x="12" y="18" width="72" height="61" rx="10"/><path d="M20 56q12-2 17-14t17 0q5 12 22 14M20 63h56" fill="none"/>',
    "handoff": '<rect x="13" y="24" width="45" height="52" rx="8"/><path d="M24 40h23m-23 11h20m-20 11h13m18-13h28m-9-9 9 9-9 9" fill="none"/>',
}
LECTURE_ICONS = {
    "01": ("drop","lungs","vial"), "02": ("lungs","pulse","brain"), "03": ("shock","heart","chart"),
    "04": ("cane","crutch","walker"), "05": ("sugar","ketone","fluid"), "06": ("shield","syringe","kidney"),
    "07": ("thermometer","thyroid","fluid"), "08": ("pulse","sugar","cell"), "09": ("thermometer","brain","cell"),
    "10": ("uterus","newborn","placenta","clock"), "11": ("monitor","pulse","heart"), "12": ("shock","handoff","chart"),
}


def ornament_markup(x, y, id_seed, name, accent, size=94):
    """Draw a gilded, abstract medical medallion with a clinical silhouette."""
    transform = f"translate({x} {y}) scale({size / 96:.4f})"
    tiles = ''.join(
        f'<rect x="{r}" y="{c}" width="8" height="8" rx="1" transform="rotate(20 {r} {c})" fill="{fill}" opacity=".75"/>'
        for r, c, fill in ((10, 14, GOLD), (77, 16, accent), (5, 63, accent), (78, 72, GOLD), (20, 81, GOLD), (66, 4, GOLD))
    )
    return (
        f'<g transform="{transform}"><defs><linearGradient id="{id_seed}" x2=".75" y2="1">'
        f'<stop stop-color="{accent}" stop-opacity=".48"/><stop offset="1" stop-color="#101c35"/>'
        f'</linearGradient></defs><circle cx="48" cy="48" r="43" fill="url(#{id_seed})" stroke="{GOLD}" stroke-width="1.5"/>'
        f'<circle cx="48" cy="48" r="38" fill="none" stroke="{accent}" stroke-opacity=".6" stroke-dasharray="1 4"/>'
        f'{tiles}<g transform="translate(14 14) scale(.70)" stroke="{GOLD}" stroke-width="3.4" '
        f'fill="{accent}" fill-opacity=".38" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}</g></g>'
    )
