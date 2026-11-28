import string


def is_camel_case(text: str) -> bool:

    if not text:
        return False

    if " " in text:
        return False

    return not text.isspace()


def from_snake_case_to_standard_convention(text: str) -> str:

    result = ""
    name_parts = text.split("_")

    for name_part in name_parts:
        result += name_part + " "

    result = result.rstrip()  # Remove trailing space
    return result


def from_camel_case_to_standard_convention(text: str) -> str:

    result = ""

    for index, char in enumerate(text):
        if index == 0:
            result += char
            continue

        is_add_space = char.isupper() or char.isdigit()
        if is_add_space:
            result += " "
            # If the next word is all in uppercase then make one space and skip it
            # E.g. indexURL -> index URL
            if index + 1 < len(text) and text[index + 1].isupper():
                result += text[index:]
                break

            result += char.lower()

        else:
            result += char

    return result


def convert_string_to_standard_convention(text: str) -> str:
    """Convert text from any convention to a lowercased text in standard convention.

    Each word of the result is delimited with a space.

    :param text: text to be converted into standard convention
    :return: lowercased text in standard convention
    """
    if not text:
        return ""

    # Convert fully uppercase text into lower case
    is_all_uppercase = all((char.isupper() or char in string.punctuation) for char in text)
    if is_all_uppercase:
        text = text.lower()

    is_snake_case = text[0].islower() and "_" in text
    if is_snake_case:
        result = from_snake_case_to_standard_convention(text)
        return result.lower()

    if is_camel_case(text):
        result = from_camel_case_to_standard_convention(text)
        return result.lower()

    return text.lower()
