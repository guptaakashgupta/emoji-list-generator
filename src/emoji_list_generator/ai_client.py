"""GitHub Copilot SDK integration."""

from __future__ import annotations

import json
from textwrap import dedent

from emoji_list_generator.errors import AIError


def _default_client_factory():
    from copilot import CopilotClient

    return CopilotClient()


class CopilotEmojiMapper:
    """Map markdown bullet text to one emoji per item."""

    def __init__(self, client_factory=None):
        self._client_factory = client_factory or _default_client_factory

    async def map_emojis(self, items: list[str]) -> list[str]:
        """Request emoji suggestions from Copilot."""

        if not items:
            return []

        from copilot.session import PermissionHandler

        prompt = _build_prompt(items)
        async with self._client_factory() as client:
            session = await client.create_session(
                on_permission_request=PermissionHandler.approve_all
            )
            reply = await session.send_and_wait(prompt)

        content = getattr(getattr(reply, "data", None), "content", None)
        return _parse_response(content, expected_count=len(items))


def _build_prompt(items: list[str]) -> str:
    item_lines = "\n".join(f"{index}. {item}" for index, item in enumerate(items, start=1))
    return dedent(
        f"""
        You are selecting exactly one relevant emoji for each markdown bullet item.
        Return JSON only.
        Rules:
        - Output a JSON array of strings
        - One emoji string per input item
        - Keep original text unchanged; do not rewrite it
        - No prose, no markdown, no explanations

        Items:
        {item_lines}
        """
    ).strip()


def _parse_response(content: object, expected_count: int) -> list[str]:
    if not isinstance(content, str):
        raise AIError("Copilot returned an invalid emoji response.")

    try:
        raw_emojis = json.loads(content)
    except json.JSONDecodeError as error:
        raise AIError("Copilot returned an invalid emoji response.") from error

    if not isinstance(raw_emojis, list):
        raise AIError("Copilot returned an invalid emoji response.")

    emojis = []
    for raw_emoji in raw_emojis:
        if not isinstance(raw_emoji, str):
            raise AIError("Copilot returned an invalid emoji response.")
        emoji = raw_emoji.strip()
        if not emoji or any(character.isspace() for character in emoji):
            raise AIError("Copilot returned an invalid emoji response.")
        emojis.append(emoji)

    if len(emojis) != expected_count:
        raise AIError(f"Copilot returned {len(emojis)} emojis for {expected_count} items.")

    return emojis
