"""Tests for the potion_permit.cipher module."""

from potion_permit.cipher import rot39


def test_rot39_symmetric():
    """ROT39 is symmetric: applying it twice returns the original."""
    original = '{"playerInventoryItemData": [{"itemIDString": "MATERIAL_TEST"}]}'
    once = rot39(original)
    twice = rot39(once)
    assert twice == original, (
        f"ROT39 not symmetric!\n  once: {once!r}\n twice: {twice!r}"
    )


def test_rot39_chars_outside_key_pass_through():
    """Characters not in the key should remain unchanged."""
    # Space, newline, tab, backtick, tilde, and semicolon are NOT in the key
    text = "`~ \t;\n"
    result = rot39(text)
    assert result == text, f"ROT39 modified chars outside key: {result!r}"


def test_rot39_known_sample():
    """Spot-check a known transformation."""
    # 'Q' at index 0 → (0 + 39) % 78 = 39 → 'Z'
    assert rot39("Q") == "Z"
    # '0' at index 77 → (77 + 39) % 78 = 38 → '6'
    assert rot39("0") == "6"
    # Rotation is symmetric
    assert rot39("Z") == "Q"
    assert rot39("6") == "0"


def test_rot39_repr():
    """rot39 can encode and decode JSON-like strings."""
    payload = '{"itemQty": 1}'
    encoded = rot39(payload)
    assert encoded != payload  # should change
    assert rot39(encoded) == payload  # and be reversible
