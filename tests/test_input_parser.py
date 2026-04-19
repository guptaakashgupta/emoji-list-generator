from emoji_list_generator.errors import InputError
from emoji_list_generator.input_parser import parse_markdown


def test_parse_markdown_extracts_bullet_items_and_preserves_other_lines():
    parsed = parse_markdown("- ship feature\nplain note\n  * write tests\n")

    assert [item.text for item in parsed.items] == ["ship feature", "write tests"]
    assert parsed.lines[1].text == "plain note"
    assert parsed.items[1].indent == "  "


def test_parse_markdown_rejects_input_without_bullets():
    try:
        parse_markdown("plain note only\n")
    except InputError as error:
        assert str(error) == "No markdown bullet points were found in the input."
    else:
        raise AssertionError("Expected InputError for input without bullets.")
