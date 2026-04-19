"""Markdown bullet parsing helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass

from emoji_list_generator.errors import InputError

_BULLET_PATTERN = re.compile(r"^(\s*)([-*+])\s+(.+)$")


@dataclass(frozen=True)
class BulletItem:
    """A single markdown bullet item."""

    indent: str
    marker: str
    text: str


@dataclass(frozen=True)
class ParsedLine:
    """A line from the markdown input."""

    text: str
    item_index: int | None


@dataclass(frozen=True)
class ParsedMarkdown:
    """Parsed markdown document."""

    lines: list[ParsedLine]
    items: list[BulletItem]


def parse_markdown(markdown: str) -> ParsedMarkdown:
    """Parse markdown and extract bullet items."""

    items: list[BulletItem] = []
    lines: list[ParsedLine] = []

    for raw_line in markdown.splitlines():
        match = _BULLET_PATTERN.match(raw_line)
        if match:
            indent, marker, text = match.groups()
            items.append(BulletItem(indent=indent, marker=marker, text=text))
            lines.append(ParsedLine(text=raw_line, item_index=len(items) - 1))
            continue
        lines.append(ParsedLine(text=raw_line, item_index=None))

    if not items:
        raise InputError("No markdown bullet points were found in the input.")

    return ParsedMarkdown(lines=lines, items=items)
