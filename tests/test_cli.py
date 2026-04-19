from io import StringIO

from emoji_list_generator.cli import run
from emoji_list_generator.errors import AIError, ClipboardError


class StubMapper:
    def __init__(self, emojis=None, error=None):
        self.emojis = emojis or []
        self.error = error
        self.received = None

    async def map_emojis(self, items):
        self.received = items
        if self.error is not None:
            raise self.error
        return self.emojis


class FakeStdin(StringIO):
    def isatty(self):
        return True


def test_run_transforms_input_and_copies_output():
    stdin = FakeStdin("- ship feature\n* write tests\n")
    stdout = StringIO()
    stderr = StringIO()
    clipboard = []
    mapper = StubMapper(["🚢", "🧪"])

    exit_code = run(
        stdin=stdin,
        stdout=stdout,
        stderr=stderr,
        emoji_mapper=mapper,
        clipboard_copy=clipboard.append,
    )

    assert exit_code == 0
    assert stdout.getvalue() == "🚢 ship feature\n🧪 write tests\n"
    assert clipboard == ["🚢 ship feature\n🧪 write tests"]
    assert mapper.received == ["ship feature", "write tests"]
    assert "Paste markdown bullet points" in stderr.getvalue()


def test_run_reports_invalid_input():
    stdin = FakeStdin("plain note only\n")
    stdout = StringIO()
    stderr = StringIO()

    exit_code = run(stdin=stdin, stdout=stdout, stderr=stderr)

    assert exit_code == 2
    assert stdout.getvalue() == ""
    assert stderr.getvalue().strip().endswith(
        "No markdown bullet points were found in the input."
    )


def test_run_reports_ai_error():
    stdin = FakeStdin("- ship feature\n")
    stdout = StringIO()
    stderr = StringIO()
    mapper = StubMapper(error=AIError("Copilot request failed: timeout"))

    exit_code = run(stdin=stdin, stdout=stdout, stderr=stderr, emoji_mapper=mapper)

    assert exit_code == 3
    assert stdout.getvalue() == ""
    assert stderr.getvalue().strip().endswith("Copilot request failed: timeout")


def test_run_wraps_unexpected_mapper_errors():
    stdin = FakeStdin("- ship feature\n")
    stdout = StringIO()
    stderr = StringIO()
    mapper = StubMapper(error=RuntimeError("timeout"))

    exit_code = run(stdin=stdin, stdout=stdout, stderr=stderr, emoji_mapper=mapper)

    assert exit_code == 3
    assert stdout.getvalue() == ""
    assert stderr.getvalue().strip().endswith("Copilot request failed: timeout")


def test_run_wraps_unexpected_clipboard_errors():
    stdin = FakeStdin("- ship feature\n")
    stdout = StringIO()
    stderr = StringIO()
    mapper = StubMapper(["🚢"])

    def broken_clipboard(_text):
        raise OSError("clipboard unavailable")

    exit_code = run(
        stdin=stdin,
        stdout=stdout,
        stderr=stderr,
        emoji_mapper=mapper,
        clipboard_copy=broken_clipboard,
    )

    assert exit_code == 4
    assert stdout.getvalue() == ""
    assert stderr.getvalue().strip().endswith(
        "Failed to copy output to clipboard: clipboard unavailable"
    )
