import pytest
import validators


# Tests for is_valid_email
@pytest.mark.parametrize(
    "email, expected",
    [
        ("user@gmail.com", True),
        ("test@gmail.com", True),
        ("user@test.com", False),
        ("admin@test.com", False),
        ("invalidemail.com", False),
        ("user@yahoo.com", True),
        ("", False),
    ]
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) == expected


# Tests for password_strength
@pytest.mark.parametrize(
    "password, expected",
    [
        ("abc", "weak"),
        ("1234567", "weak"),
        ("abcdefg", "weak"),
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
        ("abcdef12", "strong"),
        ("Password1", "strong"),
        ("1234abcd", "strong"),
        ("ABCDEFGH", "medium"),
        ("", "weak"),
    ]
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected
