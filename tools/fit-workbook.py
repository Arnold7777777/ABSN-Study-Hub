#!/usr/bin/env python3
"""Fit the NUR Lecture Library workbook's columns and rows to their text.

    python3 tools/fit-workbook.py IN.xlsx OUT.xlsx [--report] [--fit-rows]

Caroline, 25 Nov: "make the rows fit the content better"; 26 Nov: "make the text fit better across all
rows and columns". Run it last, after every other change to the workbook.

What it does, on every tab:
  * Columns: measures each cell's text in Arial's real character widths (Liberation Sans is
    metric-identical), then picks a width that holds most cells on one line, never narrower than the
    header's longest word or a nav button's label above it, never wider than 60. A column of long
    sentences (Notes, Topic, File) stops at its cap and wraps.
  * Long-text columns are left-aligned (centred paragraphs are hard to read); short ones stay centred.
  * Rows are uniform (Caroline, 2 Dec: "I need the rows to be uniform. It's a table and should be square.
    Wrap text" - she chose "same height, 3 lines"): every data row of a table is the height of three
    wrapped lines, whatever it holds. Long-text columns (Notes, Topic, File) widen, up to UNI_W, until
    about nine in ten of their cells fit in three lines. A cell that still needs more lines is top-aligned
    so its first lines show (tap it to read the rest); cells that fit stay vertically centred.
    Header rows, title/nav rows and START HERE are still fitted to their text. `--fit-rows` restores
    the old per-row fitting (25 Nov: "make the rows fit the content better").
  * START HERE keeps its hand-set column widths (merged layout); its rows are still fitted.
  * Every table row is coloured edge to edge (Caroline, 2 Dec: rows added below a table showed black,
    unfilled cells in its last columns): a cell with no fill takes its row's fill, and each tab's banding
    rule is stretched to cover column A to the last headed column, header+1 to the last entry.
  * Every border is white (Caroline, 2 Dec: "make all borders white"): any border line in any colour turns
    white, and every coloured cell outside the tables (title, nav rows) gets the thin white grid too.
  * Every table cell gets a thin white border (Caroline, 1 Dec: "all the table cells need to have white
    borders"): header row to last entry, column A to the last headed column; on START HERE, every
    coloured cell.

Sheets ignores the xlsx "auto" height on import, so heights must be written explicitly.
"""
import math
import re
import sys
import copy

import openpyxl
from openpyxl.styles import Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

try:
    from PIL import ImageFont
except ImportError:  # python3 -m pip install Pillow
    sys.exit('Pillow is needed: python3 -m pip install Pillow')

FONT_FILES = {
    False: '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    True: '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
}
_fonts = {}


def font(sz, bold):
    k = (round(sz * 4 / 3), bool(bold))
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_FILES[k[1]], k[0])
    return _fonts[k]


def is_wide(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or 0x2B00 <= o <= 0x2BFF


def px(text, sz=12, bold=False):
    """Rendered width in pixels at Sheets' 96 dpi."""
    f = font(sz, bold)
    em = round(sz * 4 / 3)
    plain = ''.join(c for c in text if not is_wide(c) and c not in '️‍')
    # x1.1 and a wide emoji: measured 26 Nov against her screenshots, Sheets draws text wider than Liberation Sans
    return f.getlength(plain) * 1.1 + sum(1.45 * em for c in text if is_wide(c))


LABEL = re.compile(r',\s*"((?:[^"]|"")*)"\s*\)\s*$')


def text_of(v):
    if v is None:
        return ''
    s = str(v)
    if s.startswith('=HYPERLINK'):
        m = LABEL.search(s)
        return m.group(1).replace('""', '"') if m else 'link'
    if s.startswith('='):
        return ''
    return s


def col_px(w):
    return w * 7               # Sheets: 1 width unit = 7 px (measured 26 Nov from her screenshot; not Excel's 7w+5)


def px_to_w(p):
    return p / 7


PAD = 12                       # padding + gridline Sheets keeps inside a cell


def wrap_lines(text, width_px, sz, bold):
    """Count lines the way Sheets word-wraps: break at spaces, split a word only if it alone is too wide."""
    n = 0
    avail = max(20, width_px - PAD)
    space = px(' ', sz, bold)
    for para in text.split('\n'):
        words = para.split(' ')
        line = 0.0
        lines = 1
        for w in words:
            ww = px(w, sz, bold)
            if ww > avail:                       # one long word (a file name): it breaks by characters
                if line:
                    lines += 1
                lines += int(ww // avail)
                line = ww % avail
                continue
            need = ww if line == 0 else line + space + ww
            if need <= avail:
                line = need
            else:
                lines += 1
                line = ww
        n += lines
    return n


HEADER_WORDS = {'Exam', 'Module', 'Course', 'Class', 'Episode', 'Notes', 'File', 'Topic', 'Lecturer', 'Recording'}


def header_row(ws):
    for r in range(1, 9):
        vals = [str(c.value).strip() for c in ws[r] if c.value is not None]
        if len(vals) >= 3 and HEADER_WORDS & set(vals):
            return r
    return None


def last_row(ws):
    for r in range(ws.max_row, 0, -1):
        if any(c.value is not None for c in ws[r]):
            return r
    return 0


def merged_maps(ws):
    top, inner = {}, set()
    for m in ws.merged_cells.ranges:
        top[(m.min_row, m.min_col)] = (m.min_col, m.max_col, m.max_row - m.min_row + 1)
        for r in range(m.min_row, m.max_row + 1):
            for c in range(m.min_col, m.max_col + 1):
                if (r, c) != (m.min_row, m.min_col):
                    inner.add((r, c))
    return top, inner


def cell_font(cell):
    f = cell.font
    return (f.sz or 10) if f else 10, bool(f and f.b)


MAX_W, MIN_W = 60, 8
UNI_LINES, UNI_W = 3, 95      # uniform rows: this many lines; long-text columns may widen up to UNI_W
UNIFORM = '--fit-rows' not in sys.argv
LINK_W = 42                    # link columns fit their longest label on one line, up to this


def fit_columns(ws, hr, last, report):
    top, inner = merged_maps(ws)
    merged_cols = {(r, c) for (r, c) in top}
    widths = {}
    for c in range(1, ws.max_column + 1):
        cells = []
        for r in range(hr + 1, last + 1):
            if (r, c) in inner or (r, c) in merged_cols:
                continue
            cell = ws.cell(r, c)
            t = text_of(cell.value)
            if t:
                sz, b = cell_font(cell)
                if str(cell.value).startswith('=HYPERLINK'):
                    b = True                   # Sheets draws link labels bold and underlined
                cells.append((cell, t, sz, b))
        head = ws.cell(hr, c)
        ht = text_of(head.value).strip()
        if not cells and not ht:
            continue
        hsz, hb = cell_font(head)
        # floor: the header's longest word, and any nav-button label in the rows above the header
        floor = max([px(w, hsz, hb) for w in ht.split()] or [0]) + PAD + 4
        for r in range(1, hr):
            if (r, c) in inner or (r, c) in top:
                continue
            cl = ws.cell(r, c)
            t = text_of(cl.value)
            if t and len(t) <= 24:             # a button label, not a sentence of instructions
                sz, b = cell_font(cl)
                floor = max(floor, max(px(s, sz, b) for s in t.split('\n')) + PAD + 4)
        if not cells:                          # header only: keep the width it had
            target = max(floor, col_px(ws.column_dimensions[L(c)].width or 13))
        else:
            full = sorted(max(px(s, sz, b) for s in t.split('\n')) + PAD + 4 for _, t, sz, b in cells)
            target = full[min(len(full) - 1, int(len(full) * 0.85))]
            short = [v for v in full if v <= 200 + PAD + 4]          # short labels (Module 12, Exam 4) never wrap
            if short:
                target = max(target, short[-1])
            if all(str(cl.value).startswith('=HYPERLINK') for cl, _, _, _ in cells):
                target = full[-1]                                     # a link column: every label on one line
        cap = 30 if ht in ('Module', 'Exam', 'Week / Module') else LINK_W if 'PowerPoint' in ht or ht in ('Original location', 'Transcript', 'Open', 'Link', 'Listen', 'Watch') else MAX_W
        if UNIFORM and cells and cap == MAX_W and px_to_w(target) > MAX_W:
            # widen until ~90% of the cells wrap into UNI_LINES lines (binary search on the real wrapper)
            lo, hi = col_px(MAX_W), col_px(UNI_W)
            def fits(wpx):
                ok = sum(1 for cl, t, sz, b in cells if wrap_lines(t, wpx, sz, b) <= UNI_LINES)
                return ok >= 0.9 * len(cells)
            if fits(lo):
                target = lo
            else:
                while hi - lo > 7:
                    mid = (lo + hi) // 2
                    lo, hi = (lo, mid) if fits(mid) else (mid, hi)
                target = hi
            cap = UNI_W
        w = max(MIN_W, min(cap, px_to_w(max(target, floor))))
        w = round(w * 2) / 2
        old = ws.column_dimensions[L(c)].width
        ws.column_dimensions[L(c)].width = w
        widths[c] = w
        long_text = cells and sorted(px(t, sz, b) for _, t, sz, b in cells)[len(cells) // 2] > 230
        for cell, t, sz, b in cells:
            al = copy.copy(cell.alignment)
            al.wrap_text = True
            if long_text and not str(cell.value).startswith('=HYPERLINK'):
                al.horizontal = 'left'
            cell.alignment = al
        if report:
            print('   %s %-24s %5s -> %5s%s' % (L(c), ht[:24], old, w, '  (left)' if long_text else ''))
    return widths


def uniform_rows(ws, first, last):
    """Every row from first to last: the height of UNI_LINES wrapped lines. Cells needing more go top-aligned."""
    top, inner = merged_maps(ws)
    dw = ws.sheet_format.defaultColWidth or 13
    width = {c: (ws.column_dimensions[L(c)].width or dw) for c in range(1, ws.max_column + 1)}
    sizes = {}
    for r in range(first, last + 1):
        for c in range(1, ws.max_column + 1):
            if ws.cell(r, c).value not in (None, ''):
                sz = cell_font(ws.cell(r, c))[0]
                sizes[sz] = sizes.get(sz, 0) + 1
    sz0 = max(sizes, key=sizes.get) if sizes else 10
    h = round(min(409, max(21, (UNI_LINES * sz0 * 4 / 3 * 1.22 + 8) * 0.75)), 1)
    over = 0
    for r in range(first, last + 1):
        ws.row_dimensions[r].height = h
        for c in range(1, ws.max_column + 1):
            if (r, c) in inner or (r, c) in top:
                continue
            cell = ws.cell(r, c)
            t = text_of(cell.value)
            if not t:
                continue
            sz, b = cell_font(cell)
            if str(cell.value).startswith('=HYPERLINK'):
                b = True
            al = copy.copy(cell.alignment)
            al.wrap_text = True
            n = wrap_lines(t, col_px(width.get(c, dw)), sz, b)
            al.vertical = 'top' if n * sz * 4 / 3 * 1.22 + 8 > h / 0.75 + 1 else 'center'
            over += al.vertical == 'top'
            cell.alignment = al
    return h, over


def fit_rows(ws, first, last):
    top, inner = merged_maps(ws)
    dw = ws.sheet_format.defaultColWidth or 13
    width = {c: (ws.column_dimensions[L(c)].width or dw) for c in range(1, ws.max_column + 1)}
    changed = 0
    for r in range(first, last + 1):
        best, anyv = 0, False
        for c in range(1, ws.max_column + 1):
            if (r, c) in inner:
                continue
            cell = ws.cell(r, c)
            t = text_of(cell.value)
            if not t:
                continue
            anyv = True
            sz, b = cell_font(cell)
            if str(cell.value).startswith('=HYPERLINK'):
                b = True
            if (r, c) in top:
                c0, c1, nrows = top[(r, c)]
                wpx = sum(col_px(width.get(k, dw)) for k in range(c0, c1 + 1))
            else:
                wpx, nrows = col_px(width.get(c, dw)), 1
            wrap = cell.alignment.wrap_text if cell.alignment else False
            lines = wrap_lines(t, wpx, sz, b) if wrap else t.count('\n') + 1
            h_px = lines * sz * 4 / 3 * 1.22 + 8
            best = max(best, h_px * 0.75 / nrows)
        if not anyv:
            continue
        h = round(min(409, max(21, best)), 1)
        rd = ws.row_dimensions[r]
        if rd.height != h:
            rd.height = h
            changed += 1
    return changed


WHITE = Side(style='thin', color='FFFFFFFF')
GRID = Border(left=WHITE, right=WHITE, top=WHITE, bottom=WHITE)


def white_borders(ws, hr, last):
    """Thin white lines round every table cell. Returns how many cells were bordered."""
    n = 0
    if hr:
        heads = [c.column for c in ws[hr] if c.value is not None and str(c.value).strip()]
        width = max(heads) if heads else 0
        cells = (ws.cell(r, c) for r in range(hr, last + 1) for c in range(1, width + 1))
    else:   # START HERE: its course blocks are the tables
        cells = (c for row in ws.iter_rows(min_row=1, max_row=last) for c in row
                 if c.fill is not None and c.fill.fill_type == 'solid'
                 and str(c.fill.fgColor.rgb or '')[-6:].upper() not in ('', 'FFFFFF', '000000'))
    for c in cells:
        c.border = GRID
        n += 1
    return n


def fill_rows(ws, hr, last):
    """No black holes: empty-fill cells take their row's colour; banding spans the whole table."""
    from openpyxl.formatting.formatting import ConditionalFormattingList
    heads = [c.column for c in ws[hr] if c.value is not None and str(c.value).strip()]
    width = max(heads) if heads else 0
    if not width or last <= hr:
        return 0
    n = 0
    for r in range(hr + 1, last + 1):
        row = [ws.cell(r, c) for c in range(1, width + 1)]
        src = next((c for c in row if c.fill is not None and c.fill.fill_type == 'solid'), None)
        if src is None:
            continue
        for c in row:
            if c.fill is None or c.fill.fill_type is None:
                # Same colour, font and alignment as the rest of its row (Caroline, 2 Dec: "I need the rows to be
                # uniform. It's a table and should be square").
                c.fill = copy.copy(src.fill)
                c.font = copy.copy(src.font)
                c.alignment = copy.copy(src.alignment)
                n += 1
            elif c.alignment is None or c.alignment.vertical is None or c.alignment.wrap_text is None:
                a = copy.copy(c.alignment) if c.alignment is not None else Alignment()
                c.alignment = Alignment(horizontal=a.horizontal, vertical='center', wrap_text=True, indent=a.indent)
    old = ws.conditional_formatting
    full = 'A%d:%s%d' % (hr + 1, L(width), last)
    new = ConditionalFormattingList()
    for cf in old:
        tops = [rg.min_row for rg in cf.sqref.ranges]
        rng = full if tops and min(tops) == hr + 1 and max(rg.max_col for rg in cf.sqref.ranges) <= width else str(cf.sqref)
        for rule in cf.rules:
            new.add(rng, rule)
    ws.conditional_formatting = new
    return n


def all_white(ws):
    """Every existing border line white; every coloured cell framed in white."""
    n = 0
    for row in ws.iter_rows():
        for c in row:
            b = c.border
            sides = {}
            for k in ('left', 'right', 'top', 'bottom'):
                sd = getattr(b, k)
                sides[k] = WHITE if (sd is not None and sd.style) else sd
            coloured = c.fill is not None and c.fill.fill_type == 'solid'
            if coloured:
                sides = {k: WHITE for k in sides}
            nb = Border(**sides)
            if nb != b:
                c.border = nb
                n += 1
    return n


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    report = '--report' in sys.argv
    if len(a) != 2:
        sys.exit(__doc__)
    wb = openpyxl.load_workbook(a[0])
    for ws in wb.worksheets:
        last = last_row(ws)
        hr = header_row(ws)
        if report:
            print('==', ws.title, 'header row', hr, 'last row', last)
        if hr and ws.title != 'START HERE':
            fit_columns(ws, hr, last, report)
        if UNIFORM and hr and ws.title != 'START HERE':
            n = fit_rows(ws, 1, hr - 1)
            uh, over = uniform_rows(ws, hr + 1, last)
            if report:
                print('   uniform rows: %spt, %d cells longer than %d lines (top-aligned)' % (uh, over, UNI_LINES))
        else:
            n = fit_rows(ws, (hr + 1) if hr else 5, last)
        if hr:
            fit_rows(ws, hr, hr)
        if hr and ws.title != 'START HERE':
            f = fill_rows(ws, hr, last)
            if report:
                print('   holes filled:', f)
        b = white_borders(ws, hr if ws.title != 'START HERE' else None, last)
        b += all_white(ws)
        if report:
            print('   rows refitted:', n, ' cells bordered:', b)
    wb.save(a[1])
    print('saved', a[1])


if __name__ == '__main__':
    main()
