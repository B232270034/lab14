import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize("address,expected", [
    ("a@b.co", True), ("", False), ("abc", False),
    pytest.param("a@@b.co", False, id="two-at"),
    pytest.param("a.b@local", False, id="no-domain-dot"),
    pytest.param("@b.co", False, id="empty-local"),
    ("a@test.com", False), ("a@sub.test.com", True),
    ("a@.com", True), ("A@TEST.COM", False),
])
def test_email(address, expected):
    assert is_valid_email(address) is expected


@pytest.mark.parametrize("value,expected", [
    ("", "weak"), ("abcdef1", "weak"), ("abcdefgh", "medium"),
    ("12345678", "medium"), ("!!!!!!!!", "medium"),
    ("abcdefg1", "strong"), ("АБВГДЕЁ2!", "strong"),
])
def test_strength(value, expected):
    assert password_strength(value) == expected
