import subprocess

import pytest

from emoji_list_generator.clipboard import copy_to_clipboard
from emoji_list_generator.errors import ClipboardError


def test_copy_to_clipboard_uses_pbcopy(monkeypatch):
    captured = {}

    def fake_run(command, *, input, text, capture_output, check):
        captured["command"] = command
        captured["input"] = input
        captured["text"] = text
        captured["capture_output"] = capture_output
        captured["check"] = check
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr("emoji_list_generator.clipboard.subprocess.run", fake_run)

    copy_to_clipboard("🚢 ship feature")

    assert captured == {
        "command": ["pbcopy"],
        "input": "🚢 ship feature",
        "text": True,
        "capture_output": True,
        "check": False,
    }


def test_copy_to_clipboard_raises_clear_error(monkeypatch):
    def fake_run(command, *, input, text, capture_output, check):
        return subprocess.CompletedProcess(command, 1, "", "boom")

    monkeypatch.setattr("emoji_list_generator.clipboard.subprocess.run", fake_run)

    with pytest.raises(ClipboardError, match="Failed to copy output to clipboard: boom"):
        copy_to_clipboard("🚢 ship feature")
