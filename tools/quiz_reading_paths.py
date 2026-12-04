#!/usr/bin/env python3
"""Index existing deep dives and storybook chapters for quiz review links."""

import argparse
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from lxml import html


ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "tools/quiz-reading-paths.json"
OUTPUT = ROOT / "assets/quiz-study/reading-paths.json"


def local_parts(url, origin=""):
    link = urlsplit(urljoin(origin, url))
    if link.scheme or link.netloc or link.path.startswith(("/", "../")):
        return "", ""
    return unquote(link.path), unquote(link.fragment)


def local_href(url, origin=""):
    page, anchor = local_parts(url, origin)
    if not page:
        return ""
    return f"{page}#{anchor}" if anchor else page


@lru_cache(maxsize=None)
def document(page):
    return html.fromstring((ROOT / page).read_text(encoding="utf-8"))


def has_anchor(href):
    page, anchor = local_parts(href)
    return bool(
        page and anchor and page.endswith(".html") and (ROOT / page).is_file()
        and document(page).xpath("//*[@id=$anchor]", anchor=anchor)
    )


def deep_dive_pages():
    pages = set()
    tiles = document("index.html").xpath("//a[contains(concat(' ',normalize-space(@class),' '),' tile ')]")
    for tile in tiles:
        title = tile.xpath("string(.//*[contains(concat(' ',normalize-space(@class),' '),' name ')])")
        if not title.strip().endswith("Deep Dives"):
            continue
        page, _ = local_parts(tile.get("href", ""))
        if not page.endswith(".html") or not (ROOT / page).is_file():
            continue
        cards = document(page).xpath("//a[@href and contains(concat(' ',normalize-space(@class),' '),' card ')]")
        if not cards:
            pages.add(page)
        for card in cards:
            target, _ = local_parts(card.get("href"), page)
            if target.endswith(".html") and (ROOT / target).is_file():
                pages.add(target)
    return sorted(pages)


def storybook_paths():
    candidates = defaultdict(set)
    pages = [*ROOT.glob("*.html"), *(ROOT / "module-stories").glob("*.html")]
    for file in pages:
        if b'ms-topic-body' not in file.read_bytes():
            continue
        page = file.relative_to(ROOT).as_posix()
        chapters = document(page).xpath("//*[@id and contains(concat(' ',normalize-space(@class),' '),' ms-topic-body ')]")
        for chapter in chapters:
            title = " ".join(chapter.getparent().xpath("string(./summary)").split())
            if not title:
                continue
            destination = f"{page}#{chapter.get('id')}"
            for link in chapter.xpath(".//a[@href and normalize-space()='Read the full explanation']"):
                source = local_href(link.get("href"), page)
                if source and source != destination and has_anchor(source):
                    candidates[source].add((destination, title, "storybook"))
    # An ambiguous source needs a curated choice, so do not pick by page order.
    return {source: list(targets) for source, targets in candidates.items() if len(targets) == 1}


def curated_paths(related):
    for group in json.loads(RULES.read_text(encoding="utf-8")):
        kind, target, label = group["kind"], group["target"], group["label"]
        if kind not in {"storybook", "deep-dive"} or not label.strip() or not has_anchor(target):
            raise ValueError(f"Invalid quiz reading destination: {target}")
        for source in group["sources"]:
            if not has_anchor(source) or source == target:
                raise ValueError(f"Invalid quiz reading source: {source}")
            row = (target, label, kind)
            records = related.setdefault(source, [])
            # An explicit choice takes precedence when a storybook already links to this source.
            records[:] = [other for other in records if other[2] != kind]
            records.append(row)


def render():
    related = storybook_paths()
    curated_paths(related)
    return json.dumps(
        {"deepDives": deep_dive_pages(), "related": related},
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def update(check=False):
    text = render()
    if check:
        current = OUTPUT.exists() and OUTPUT.read_text(encoding="utf-8") == text
        print(f"Quiz reading paths: {'current' if current else 'STALE'}")
        return current
    OUTPUT.write_text(text, encoding="utf-8")
    print("Wrote quiz reading paths.")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(0 if update(check=args.check) else 1)
