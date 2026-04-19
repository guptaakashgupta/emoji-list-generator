import pytest

from emoji_list_generator.input_parser import parse_markdown
from emoji_list_generator.transform import apply_emojis


def test_apply_emojis_replaces_only_bullet_markers():
    parsed = parse_markdown("- ship feature\nplain note\n  * write tests\n")

    result = apply_emojis(parsed, ["🚢", "🧪"])

    assert result == "🚢 ship feature\nplain note\n  🧪 write tests"


def test_apply_emojis_rejects_mismatched_emoji_count():
    parsed = parse_markdown("- ship feature\n* write tests\n")

    with pytest.raises(ValueError, match="Expected 2 emojis but received 1."):
        apply_emojis(parsed, ["🚢"])
