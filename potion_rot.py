#!/usr/bin/env python3
"""
Potion Permit Save Obfuscation Tool

Convert between .rjson (obfuscated) and .json (readable) save files.
Uses ROT39 cipher — symmetric, so the same command both encodes and decodes.

Usage:
    python potion_rot.py save.rjson       # deobfuscate -> save.rjson.json
    python potion_rot.py save.json        # obfuscate   -> save.json.rotated
    python potion_rot.py save.rjson -o save.json   # explicit output
"""

import argparse

_KEY = "QDXkW<_(V?cqK.lJ>-*y&zv9prf8biYCFeMxBm6ZnG3H4OuS1UaI5TwtoA#Rs!,7d2@L^gNhj)EP$0"
_KEY_LEN = 78
_ROT = 39  # symmetric: 39 + 39 = 78 ≡ 0 (mod 78)


def rot39(text: str) -> str:
    """Apply ROT39 cipher: replace each char with one 39 steps ahead in the key.
    Characters not in the key pass through unchanged."""
    return "".join(
        _KEY[(_KEY.index(c) + _ROT) % _KEY_LEN] if c in _KEY else c for c in text
    )


def main():
    parser = argparse.ArgumentParser(
        description="Potion Permit Save Obfuscation Tool",
        epilog="ROT39 is symmetric — the same command obfuscates and deobfuscates.",
    )
    parser.add_argument("input", help="Input save file (.rjson or .json)")
    parser.add_argument("-o", "--output", help="Output file path (optional)")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = f.read()

    result = rot39(data)

    if args.output:
        out_path = args.output
    else:
        out_path = (
            args.input + ".json"
            if args.input.lower().endswith(".rjson")
            else args.input + ".rotated"
        )

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(result)

    print(f"Done — wrote {len(result)} bytes to {out_path}")


if __name__ == "__main__":
    main()
