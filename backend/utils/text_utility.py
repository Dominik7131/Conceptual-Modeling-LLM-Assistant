import re
from collections.abc import Iterable, Mapping

# A list marker at the start of a line, followed by whitespace: "- ", "* ", "• ", "(a) ", "(iv) ", "a) ", "B. ",
# "15) ", "3. ", "IV. ", "aa) ". Two letters count only with ")", so sentences such as "No. 5 is ..." stay text.
BULLET_POINT_MARKER = re.compile(r"(?:[-*•]|\(\w{1,3}\)|(?:\d{1,3}|[A-Za-z]|[IVXivx]{2,4})[.)]|[a-z]{2}\))\s+")


def prettify_messages(messages: Iterable[Mapping[str, object]]) -> str:
    """Return the messages as text with one "role: content" line per message."""
    return "".join(f"{message['role']}: {message['content']}\n" for message in messages)


def get_bullet_point_marker(text: str) -> str:
    """Return the bullet point marker the text starts with, including the whitespace after it, or ""."""
    match = BULLET_POINT_MARKER.match(text)
    return match.group(0) if match else ""


def is_bullet_point(text: str) -> bool:
    """Return whether the text starts with a bullet point marker such as "-", "(a)", "I)" or "15."."""
    return bool(get_bullet_point_marker(text))
