#!/usr/bin/env python3
"""
Smoke tests for pure functions in BoursoBankScrap.py.
No network calls — safe to run in CI without credentials.
"""
import sys
import os
import pytest

# Make the root importable without installing
sys.path.insert(0, os.path.dirname(__file__))

from BoursoBankScrap import (
    extract_token_from_login,
    build_encoded_password,
    safe_filename_part,
    __version__,
)


# ---------- safe_filename_part ----------

def test_safe_filename_part_alphanumeric():
    assert safe_filename_part("abc123") == "abc123"

def test_safe_filename_part_replaces_special_chars():
    assert safe_filename_part("hello world/foo") == "hello_world_foo"

def test_safe_filename_part_keeps_dots_and_dashes():
    assert safe_filename_part("account-1.2") == "account-1.2"

def test_safe_filename_part_empty():
    assert safe_filename_part("") == ""


# ---------- extract_token_from_login ----------

def test_extract_token_form_bracket_syntax():
    html = '<input name="form[_token]" value="abc123" type="hidden" />'
    assert extract_token_from_login(html) == "abc123"

def test_extract_token_fallback_plain_token():
    html = '<input name="_token" value="xyz789" type="hidden" />'
    assert extract_token_from_login(html) == "xyz789"

def test_extract_token_missing_returns_none():
    html = "<html><body>no token here</body></html>"
    assert extract_token_from_login(html) is None

def test_extract_token_prefers_form_bracket_over_plain():
    html = (
        '<input name="form[_token]" value="preferred" type="hidden" />'
        '<input name="_token" value="fallback" type="hidden" />'
    )
    assert extract_token_from_login(html) == "preferred"


# ---------- build_encoded_password ----------

def test_build_encoded_password_basic():
    mapping = {1: "AAA", 2: "BBB", 3: "CCC"}
    assert build_encoded_password("123", mapping) == "AAA|BBB|CCC"

def test_build_encoded_password_single_digit():
    mapping = {0: "ZZZ"}
    assert build_encoded_password("0", mapping) == "ZZZ"

def test_build_encoded_password_missing_digit_raises():
    mapping = {1: "AAA"}
    with pytest.raises(ValueError, match="No mapping for digit 2"):
        build_encoded_password("12", mapping)

def test_build_encoded_password_repeated_digits():
    mapping = {5: "FFF"}
    assert build_encoded_password("555", mapping) == "FFF|FFF|FFF"


# ---------- version ----------

def test_version_is_string():
    assert isinstance(__version__, str)

def test_version_has_semver_format():
    parts = __version__.split(".")
    assert len(parts) == 3
    assert all(p.isdigit() for p in parts)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))

