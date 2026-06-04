"""
ROT39 cipher — symmetric obfuscation for Potion Permit save files.

The cipher replaces each character with one 39 positions ahead in a 78-character
key string. Since 39 + 39 ≡ 0 (mod 78), the same operation both encodes and
decodes.
"""

_KEY = "QDXkW<_(V?cqK.lJ>-*y&zv9prf8biYCFeMxBm6ZnG3H4OuS1UaI5TwtoA#Rs!,7d2@L^gNhj)EP$0"
_KEY_LEN = 78
_ROT = 39


def rot39(text: str) -> str:
    """Apply ROT39 cipher: replace each char with one 39 steps ahead in the key.

    Characters not in the key pass through unchanged.
    Symmetric — ``rot39(rot39(text)) == text``.
    """
    return "".join(
        _KEY[(_KEY.index(c) + _ROT) % _KEY_LEN] if c in _KEY else c for c in text
    )
