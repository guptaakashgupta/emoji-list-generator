"""Clipboard integration."""

from __future__ import annotations

import subprocess

from emoji_list_generator.errors import ClipboardError


def copy_to_clipboard(text: str) -> None:
    """Copy text to the macOS clipboard."""

    result = subprocess.run(
        ["pbcopy"],
        input=text,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or "pbcopy exited with a non-zero status."
        raise ClipboardError(f"Failed to copy output to clipboard: {detail}")
