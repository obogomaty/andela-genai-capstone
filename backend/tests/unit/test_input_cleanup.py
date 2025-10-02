from app.utils.input_cleanup import clean_input


def test_basic_cleanup():
    # Test basic string cleanup
    assert clean_input("  hello  world  ") == "hello world"
    assert clean_input("multiple     spaces") == "multiple spaces"
    assert clean_input("\n\twhitespace\r\n") == "whitespace"


def test_html_cleanup():
    # Test HTML removal
    assert clean_input("<p>Hello</p>") == "Hello"
    assert clean_input("<b>Bold</b> and <i>italic</i>") == "Bold and italic"
    assert clean_input("<script>alert('xss')</script>text") == "text"
    assert clean_input('<div class="test">Content</div>') == "Content"


def test_markdown_cleanup():
    # Test markdown formatting removal
    assert clean_input("**bold** text") == "**bold** text"
    assert clean_input("_italic_ text") == "_italic_ text"
    assert clean_input("`code` block") == "`code` block"
    assert clean_input("# heading") == "# heading"


def test_special_characters():
    # Test special character handling
    assert clean_input("hello@world!") == "hello@world!"
    assert clean_input("dollar$sign") == "dollar$sign"
    assert clean_input("hash#tag") == "hash#tag"
    assert clean_input("percent%20") == "percent%20"


def test_unicode_handling():
    # Test Unicode character handling
    assert clean_input("café") == "café"
    assert clean_input("über") == "über"
    assert clean_input("español") == "español"
    assert clean_input("中文") == "中文"


def test_control_characters():
    # Test control character removal
    assert clean_input("hello\x00world") == "helloworld"
    assert clean_input("test\x1fing") == "testing"
    assert clean_input("new\x7fline") == "newline"


def test_empty_input():
    # Test empty and whitespace-only input
    assert clean_input("") == ""
    assert clean_input(" ") == ""
    assert clean_input("\n\t\r") == ""


def test_long_input():
    # Test long input handling
    long_text = "a" * 1000
    assert len(clean_input(long_text)) == 1000

    mixed_long_text = "a b " * 1000
    assert " " in clean_input(mixed_long_text)
    assert len(clean_input(mixed_long_text).split()) == 2000


def test_mixed_content():
    # Test mixed content cleanup
    mixed_input = """
    <p>Hello</p>
    **markdown**
    <script>alert('test')</script>
    Unicode: café
    Special: @#$%
    """
    cleaned = clean_input(mixed_input)
    assert "Hello" in cleaned
    assert "**markdown**" in cleaned
    assert "script" not in cleaned
    assert "café" in cleaned
    assert "@#$%" in cleaned


def test_edge_cases():
    # Test edge cases
    assert clean_input(None) == ""
    assert clean_input("   ") == ""
    assert clean_input("\u200b\u200c\u200d") == ""  # Zero-width characters
    assert clean_input("🌟💫✨") == "🌟💫✨"  # Emojis


def test_zero_width_characters():
    # Test zero-width character removal
    assert clean_input("\u200b\u200c\u200d") == ""
    assert clean_input("hello\u200bworld") == "helloworld"


def test_non_string_inputs():
    # Test non-string inputs
    assert clean_input(None) == ""
    assert clean_input(12345) == ""
    assert clean_input(["list", "of", "strings"]) == ""
    assert clean_input({"key": "value"}) == ""


def test_mixed_languages():
    # Test mixed language inputs
    assert clean_input("Hello こんにちは 안녕하세요") == "Hello こんにちは 안녕하세요"


def test_excessive_whitespace():
    # Test excessive whitespace
    assert clean_input("   multiple    spaces   ") == "multiple spaces"
    assert clean_input("\n\nnewlines\n\n") == "newlines"
    assert clean_input("\t\ttabs\t\t") == "tabs"


def test_custom_options():
    # Test custom options
    assert clean_input("<p>Hello</p>", remove_html=False) == "<p>Hello</p>"
    assert clean_input("hello\x00world", remove_control_chars=False) == "hello\x00world"
