#!/usr/bin/env python3
"""
Set itemQty to 999 for all MATERIAL_, POTION_, and FOOD_ items in a Potion Permit save file.

Handles both deobfuscated .json and obfuscated .rjson files —
if the input is valid JSON it's used directly, otherwise ROT39
deobfuscation is applied first.

Usage:
    uv run material_qty.py GameSave1.rjson             # deobfuscates, modifies, writes back
    uv run material_qty.py GameSave1.rjson.json        # already deobfuscated
    uv run material_qty.py save.rjson -o save_modded.rjson
"""

import json
import argparse

_KEY = "QDXkW<_(V?cqK.lJ>-*y&zv9prf8biYCFeMxBm6ZnG3H4OuS1UaI5TwtoA#Rs!,7d2@L^gNhj)EP$0"
_KEY_LEN = 78
_ROT = 39


def rot39(text: str) -> str:
    """Apply ROT39 cipher — symmetric, so encoding and decoding are the same."""
    return "".join(
        _KEY[(_KEY.index(c) + _ROT) % _KEY_LEN] if c in _KEY else c for c in text
    )


def load_json(path: str) -> dict:
    """Load JSON, deobfuscating via ROT39 if the raw file isn't valid JSON."""
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Not valid JSON — try ROT39 deobfuscation
        decoded = rot39(raw)
        return json.loads(decoded)


def main():
    parser = argparse.ArgumentParser(
        description="Set itemQty to 999 for all MATERIAL_ items in a Potion Permit save file."
    )
    parser.add_argument(
        "input", help="Input save file (.rjson obfuscated or .json deobfuscated)"
    )
    parser.add_argument(
        "-o", "--output", help="Output file path (default: overwrites input)"
    )
    args = parser.parse_args()

    data = load_json(args.input)

    inventory = data.get("playerInventoryItemData", [])
    modified = 0

    for item in inventory:
        id_str = item.get("itemIDString", "")
        if (
            id_str.startswith("MATERIAL_")
            or id_str.startswith("POTION_")
            or id_str.startswith("FOOD_")
            or id_str == "GIFT_MOON_CLOVE"
        ):
            item["itemQty"] = 999
            modified += 1

    out_path = args.output or args.input
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print(f"Done — set itemQty to 999 for {modified} MATERIAL_ items in {out_path}")


if __name__ == "__main__":
    main()
