"""Max-quantity operations: set item quantities to 999."""

import json
import argparse
import shutil
from pathlib import Path

from .cipher import rot39
from .utils import load_json


def _is_obfuscated(path: Path) -> bool:
    """Return True if the file appears to be obfuscated (.rjson extension)."""
    return path.suffix.lower() == ".rjson"


def _max_resources(data: dict) -> dict:
    """Set gold, wood, and stone to max values. Returns a dict of what was set."""
    overrides = {"gold": 999999, "wood": 99999, "stone": 99999}
    applied = {}
    for key, val in overrides.items():
        if key in data:
            data[key] = val
            applied[key] = val
    return applied


def _max_qty_in_place(data: dict) -> int:
    """Mutate item quantities to 999 in-place. Returns count of modified items."""
    inventory = data.get("playerInventoryItemData", [])
    modified = 0
    for item in inventory:
        id_str = item.get("itemIDString", "")
        if (
            id_str.startswith(("MATERIAL_", "POTION_", "FOOD_"))
            or id_str == "GIFT_MOON_CLOVE"
            or id_str.endswith("_WORM")
        ):
            item["itemQty"] = 999
            modified += 1
    return modified


def _backup(path: Path) -> Path:
    """Rename *path* to *path*.bak and return the backup path."""
    bak = path.with_name(path.name + ".bak")
    shutil.move(str(path), str(bak))
    return bak


def build_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``max-qty`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "max-qty",
            help="Set item quantities to 999 and resources to max",
            description="Set itemQty to 999, and gold/wood/stone to max values. "
            "The original file is backed up with a .bak extension. "
            "For .rjson (obfuscated) input, the output is re-obfuscated. "
            "For .json (deobfuscated) input, a re-obfuscated copy is also produced.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Set itemQty to 999, and gold/wood/stone to max values. "
            "The original file is backed up with a .bak extension. "
            "For .rjson (obfuscated) input, the output is re-obfuscated. "
            "For .json (deobfuscated) input, a re-obfuscated copy is also produced.",
        )
    parser.add_argument("input", help="Input save file (.rjson or .json)")
    parser.add_argument(
        "-o", "--output", help="Output file path (default: overwrites input)"
    )
    return parser


def run(args) -> None:
    """Execute the max-qty command."""
    src = Path(args.input)
    obfuscated = _is_obfuscated(src)

    # Backup the original
    bak = _backup(src)
    print(f"Backed up original → {bak}")

    # Load (deobfuscating if needed)
    data = load_json(bak)

    # Apply max-qty
    modified = _max_qty_in_place(data)
    res = _max_resources(data)

    parts = []
    if modified:
        parts.append(f"set itemQty to 999 for {modified} items")
    if res:
        parts.append(f"resources: {', '.join(f'{k}={v}' for k, v in res.items())}")
    summary = "; ".join(parts)

    json_bytes = json.dumps(data, indent=4, ensure_ascii=False)

    if args.output:
        # Explicit output path — write raw JSON there
        dst = Path(args.output)
        dst.write_text(json_bytes, encoding="utf-8")
        print(f"Done — {summary} in {dst}")
        return

    if obfuscated:
        # Obfuscated in → max-qty → re-obfuscate out (same name)
        result = rot39(json_bytes)
        src.write_text(result, encoding="utf-8")
        print(f"Done — {summary} in {src} (obfuscated)")
    else:
        # Deobfuscated in → max-qty → JSON out + obfuscated copy
        src.write_text(json_bytes, encoding="utf-8")
        print(f"Done — {summary} in {src}")

        rjson_path = src.with_suffix(".rjson")
        rjson_path.write_text(rot39(json_bytes), encoding="utf-8")
        print(f"Re-obfuscated copy written to {rjson_path}")
