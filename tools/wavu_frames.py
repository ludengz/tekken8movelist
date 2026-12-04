# -*- coding: utf-8 -*-
"""Frame advantage for the five pipeline pages, from saved Wavu movelists.

    python tools/wavu_frames.py PAGE.html key

PAGE.html is a saved ``https://wavu.wiki/t/{Char}_movelist``. Writes
``wavu_{key}_adv.txt``, one ``command|on block|on hit|on counter hit`` line per
move card, values exactly as Wavu writes them. The 38 generator pages do not
need this: their ``source/{key}.json`` already carries the three fields.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
CARD = re.compile(r'<div class="movedata [^"]*" id="([^"]+)">')
ZERO_WIDTH = re.compile("[\u200b\u200c\u200d\ufeff]")


def field(card: str, name: str) -> str:
    match = re.search(rf'<div class="movedata-{name}">(.*?)</div>', card, re.S)
    if not match:
        return ""
    text = html.unescape(re.sub(r"<[^>]+>", "", match.group(1)))
    return re.sub(r"\s+", " ", ZERO_WIDTH.sub("", text)).strip()


def cards(markup: str) -> list[tuple[str, str, str, str]]:
    found = list(CARD.finditer(markup))
    rows = []
    for index, match in enumerate(found):
        end = found[index + 1].start() if index + 1 < len(found) else len(markup)
        card = markup[match.start() : end]
        command = html.unescape(match.group(1)).split("-", 1)[1]
        rows.append(
            (command, field(card, "block"), field(card, "hit"), field(card, "ch"))
        )
    return rows


def main() -> int:
    page, key = sys.argv[1:3]
    rows = cards(Path(page).read_text(encoding="utf-8"))
    if not rows:
        raise SystemExit(f"{page}: no move cards found")
    out = TOOLS / f"wavu_{key}_adv.txt"
    out.write_text(
        "".join("|".join(value.replace("|", "/") for value in row) + "\n" for row in rows),
        encoding="utf-8",
        newline="\n",
    )
    print(f"{key}: {len(rows)} cards, {sum(bool(row[1]) for row in rows)} with on-block")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
