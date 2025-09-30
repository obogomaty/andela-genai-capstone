import re
import unicodedata

from bs4 import BeautifulSoup

spaces_regex = re.compile(r"\s+")
zero_width_regex = re.compile(r"[\u200B\u200C\u200D\uFEFF]")  # Zero-width characters


def clean_input(text: str, remove_html: bool = True, remove_control_chars: bool = True) -> str:
    if not isinstance(text, str):
        return ""

    # Remove HTML tags if specified
    if remove_html:
        soup = BeautifulSoup(text, "html.parser")
        text = soup.get_text()

    # Remove zero-width characters
    text = zero_width_regex.sub("", text)

    # Remove control characters if specified
    if remove_control_chars:
        text = "".join(ch for ch in text if unicodedata.category(ch)[0] != "C")
        text = re.sub(r"[\x00-\x1F\x7F-\x9F]", "", text)

    # Normalize whitespace
    text = spaces_regex.sub(" ", text).strip()

    return text
