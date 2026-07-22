from flask import current_app


def validate_title(title: object) -> str:
    if not isinstance(title, str):
        raise ValueError("Title must be a string")

    normalized_title = title.strip()
    if not normalized_title or len(normalized_title) > current_app.config["TITLE_MAX_LENGTH"]:
        raise ValueError("Title must contain 1 to 200 non-whitespace characters")
    return normalized_title