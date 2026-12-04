# -*- coding: utf-8 -*-
"""The on-block / on-hit cells of the frames view, shared by both page families.

Values are Wavu's and are never recomputed. The suffix letters (`+27a`, `-5d`)
are defined on wavu.wiki/t/Notation and explained in the legend.
"""

from __future__ import annotations

import re
from html import escape

ADVANTAGE_NUMBER = re.compile(r"(?<![\d.])([+\-±]?)(\d+)")
# Longest text each column can show on two lines at its width; past this the
# cell shows the first variant and keeps the whole value in its tooltip.
ADVANTAGE_LIMITS = {"blk": 11, "ohit": 14}


def advantage_text(value: str) -> str:
    """Wavu's frame-advantage value, minus wiki furniture.

    The value itself is never recomputed: `+27a (+17)`, `-12~-11` and a
    trailing `?` are Wavu's statements, uncertainty included. Only reference
    marks (`-6[1]`) go, and a bare `-` or `N/A` is Wavu's way of writing
    nothing at all.
    """
    text = re.sub(r"\[\d+\]", "", value or "")
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"(?<=\S)\(", " (", text)
    return "" if text in {"", "-", "N/A"} else text


def advantage_class(text: str) -> str:
    """`plus` when every frame count in an on-block value is positive, `punish`
    when every one is -10 or worse, nothing in between.

    -10 because the fastest attacks in the game are i10. A range has to clear
    the line at both ends: `-12~-8` is not claimed as punishable.
    """
    values = []
    for sign, digits in ADVANTAGE_NUMBER.findall(text):
        values.append(-int(digits) if sign == "-" else int(digits))
    if not values:
        return ""
    if min(values) > 0:
        return "plus"
    if max(values) <= -10:
        return "punish"
    return ""


def advantage_markup(
    text: str, limit: int, *, one_line: bool = False
) -> tuple[str, str]:
    """(display html, title attribute) for one frame-advantage value.

    A range or an alternative may wrap after its `~` or `/`, and nowhere else:
    `-18d` split over two lines reads as two numbers. `one_line` is for a value
    that shares its cell with another line and has no second one to wrap onto:
    past the limit it keeps only its first number (`+14d (-3) FDFA` -> `+14d…`).
    """
    display, title = text, ""
    if len(text) > limit:
        title = f' title="{escape(text, quote=True)}"'
        first = re.split(
            r"\s+" if one_line else r"\s*/\s*", text, maxsplit=1
        )[0]
        if first != text:
            display = first + "…"
    html = re.sub(r"([~/])", lambda match: match[1] + "<wbr>", escape(display))
    # a browser may also break after `?`, which is Wavu's "not certain" mark
    html = re.sub(
        r"[^\s<>]*\?[a-z]+",
        lambda match: f'<span class="nb">{match[0]}</span>',
        html,
    )
    return html, title


def render_advantage_cells(move: dict, s: dict) -> list[str]:
    """The on-block and on-hit cells of the frames view.

    They sit beside 伤害/判定 in every row and the page shows one pair at a
    time (`body.fd-mode`). The counter-hit value appears only where Wavu lists
    one that differs, as a second line of the on-hit cell.
    """
    block = advantage_text(move.get("block", ""))
    hit = advantage_text(move.get("hit", ""))
    counter = advantage_text(move.get("counter_hit", ""))
    if counter == hit:
        counter = ""

    block_html, block_title = advantage_markup(block, ADVANTAGE_LIMITS["blk"])
    tone = advantage_class(block)
    classes = "blk" + (f" {tone}" if tone else "")
    cells = [
        f'<td class="{classes}"{block_title}>'
        f'<i class="adl">{s["advBlock"]}</i>{block_html or s["dash"]}</td>'
    ]
    hit_html, hit_title = advantage_markup(
        hit, ADVANTAGE_LIMITS["ohit"] - (2 if counter else 0), one_line=bool(counter)
    )
    body = f'<i class="adl">{s["advHit"]}</i>{hit_html or s["dash"]}'
    if counter:
        counter_html, counter_title = advantage_markup(
            counter, ADVANTAGE_LIMITS["ohit"] - 3
        )
        body += f'<span class="adch"{counter_title}><b>CH</b> {counter_html}</span>'
    cells.append(f'<td class="ohit"{hit_title}>{body}</td>')
    return cells


def column_switch(s: dict) -> str:
    """The title-band switch between the two column pairs."""
    return (
        f'<div class="ntgl" id="clgl" aria-label="{escape(s["colsAria"], quote=True)}">'
        f'{s["colsLabel"]}<span class="seg">'
        '<button type="button" id="cdm" class="on" aria-pressed="true">'
        f'{s["colsDmg"]}</button>'
        '<button type="button" id="cfd" aria-pressed="false">'
        f'{s["colsFd"]}</button></span></div>'
    )


def column_heads(s: dict) -> str:
    """The two header cells the frames view adds."""
    return (
        f'<th class="c-blk">{s["thBlock"]}</th>'
        f'<th class="c-hit">{s["thOnHit"]}</th>'
    )
