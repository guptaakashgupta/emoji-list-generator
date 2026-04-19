import asyncio

import pytest

from emoji_list_generator.ai_client import CopilotEmojiMapper
from emoji_list_generator.errors import AIError


class FakeReplyData:
    def __init__(self, content):
        self.content = content


class FakeReply:
    def __init__(self, content):
        self.data = FakeReplyData(content)


class FakeSession:
    def __init__(self, content):
        self.content = content
        self.prompts = []

    async def send_and_wait(self, prompt):
        self.prompts.append(prompt)
        return FakeReply(self.content)


class FakeClientContext:
    def __init__(self, session):
        self.session = session

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def create_session(self, **_kwargs):
        return self.session


def test_map_emojis_returns_json_array_from_copilot_reply():
    session = FakeSession('["🚢", "🧪"]')
    mapper = CopilotEmojiMapper(client_factory=lambda: FakeClientContext(session))

    result = asyncio.run(mapper.map_emojis(["ship feature", "write tests"]))

    assert result == ["🚢", "🧪"]
    assert "ship feature" in session.prompts[0]


def test_map_emojis_rejects_non_json_reply():
    session = FakeSession("not json")
    mapper = CopilotEmojiMapper(client_factory=lambda: FakeClientContext(session))

    with pytest.raises(AIError, match="Copilot returned an invalid emoji response."):
        asyncio.run(mapper.map_emojis(["ship feature"]))


def test_map_emojis_rejects_wrong_result_count():
    session = FakeSession('["🚢"]')
    mapper = CopilotEmojiMapper(client_factory=lambda: FakeClientContext(session))

    with pytest.raises(AIError, match="Copilot returned 1 emojis for 2 items."):
        asyncio.run(mapper.map_emojis(["ship feature", "write tests"]))
