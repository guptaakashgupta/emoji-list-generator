"""CLI entry point."""

from __future__ import annotations

import asyncio
import sys

from emoji_list_generator.ai_client import CopilotEmojiMapper
from emoji_list_generator.clipboard import copy_to_clipboard
from emoji_list_generator.errors import AIError, AppError, ClipboardError
from emoji_list_generator.input_parser import parse_markdown
from emoji_list_generator.transform import apply_emojis


def run(
    *,
    stdin=sys.stdin,
    stdout=sys.stdout,
    stderr=sys.stderr,
    emoji_mapper=None,
    clipboard_copy=copy_to_clipboard,
) -> int:
    """Run the CLI."""

    try:
        if stdin.isatty():
            stderr.write("Paste markdown bullet points, then press Ctrl-D when finished.\n")

        markdown = stdin.read()
        parsed = parse_markdown(markdown)
        mapper = emoji_mapper or CopilotEmojiMapper()
        try:
            emojis = asyncio.run(mapper.map_emojis([item.text for item in parsed.items]))
        except AppError:
            raise
        except Exception as error:
            raise AIError(f"Copilot request failed: {error}") from error

        output = apply_emojis(parsed, emojis)
        try:
            clipboard_copy(output)
        except AppError:
            raise
        except Exception as error:
            raise ClipboardError(f"Failed to copy output to clipboard: {error}") from error

        stdout.write(output)
        if markdown.endswith("\n"):
            stdout.write("\n")
        return 0
    except AppError as error:
        stderr.write(f"{error}\n")
        return error.exit_code


def main() -> int:
    """Console script entry point."""

    raise SystemExit(run())
