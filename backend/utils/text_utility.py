def prettify_messages(messages: list[dict[str, str]]) -> str:
    """Return the messages as text with one "role: content" line per message."""
    return "".join(f"{message['role']}: {message['content']}\n" for message in messages)


def is_bullet_point(text: str) -> bool:
    """Return whether the text starts with a bullet point marker such as "-", "(a)", "I)" or "15."."""
    if not text:
        return False

    # E.g.: - text, * text, (a) text
    if text[0] in "-*(":
        return True

    # For example text starts with: "I)", "a)", "I." or "15)", "aa)", "15."
    return text[1:2] in (")", ".") or text[2:3] in (")", ".")
