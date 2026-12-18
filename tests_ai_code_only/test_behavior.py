"""Characterization tests for Starter only."""
import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize("address,expected", [
    ("abc", False), ("a@test.com", False), ("a@b.co", True),
    ("a@@b.co", True), ("@b.co", True), ("a@b", True),
])
def test_original_email(address, expected):
    assert is_valid_email(address) is expected


@pytest.mark.parametrize("value,expected", [
    ("abc1", "weak"), ("abcdefgh", "medium"), ("abcdefg1", "strong"),
])
def test_original_strength(value, expected):
    assert password_strength(value) == expected
