import pytest

from todo_app.validation import validate_title


def test_validate_title_strips_surrounding_whitespace(app):
    with app.app_context():
        assert validate_title("  Buy milk  ") == "Buy milk"


def test_validate_title_accepts_maximum_length(app):
    title = "a" * 200

    with app.app_context():
        assert validate_title(title) == title


@pytest.mark.parametrize("title", ["", "   ", "a" * 201, None])
def test_validate_title_rejects_invalid_values(app, title):
    with app.app_context(), pytest.raises(ValueError):
        validate_title(title)