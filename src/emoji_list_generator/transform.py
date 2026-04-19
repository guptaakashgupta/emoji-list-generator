"""Markdown transformation helpers."""

from __future__ import annotations

from emoji_list_generator.input_parser import ParsedMarkdown


def apply_emojis(parsed: ParsedMarkdown, emojis: list[str]) -> str:
    """Replace bullet markers with emojis."""

    if len(emojis) != len(parsed.items):
        raise ValueError(
            f"Expected {len(parsed.items)} emojis but received {len(emojis)}."
        )

    rendered_lines: list[str] = []
    for line in parsed.lines:
        if line.item_index is None:
            rendered_lines.append(line.text)
            continue

        item = parsed.items[line.item_index]
        emoji = emojis[line.item_index]
        rendered_lines.append(f"{item.indent}{emoji} {item.text}")

    return "\n".join(rendered_lines)
