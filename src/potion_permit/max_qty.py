"""Max-quantity operations: set item quantities to 999."""

import json
import argparse
from pathlib import Path

from .utils import load_json


def build_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``max-qty`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "max-qty",
            help="Set item quantities to 999",
            description="Set itemQty to 999 for MATERIAL_, POTION_, FOOD_, and other targeted items.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Set itemQty to 999 for MATERIAL_, POTION_, FOOD_, and other targeted items.",
        )
    parser.add_argument("input", help="Input save file (.rjson or .json)")
    parser.add_argument(
        "-o", "--output", help="Output file path (default: overwrites input)"
    )
    return parser


def run(args) -> None:
    """Execute the max-qty command."""
    data = load_json(args.input)

    inventory = data.get("playerInventoryItemData", [])
    modified = 0

    for item in inventory:
        id_str = item.get("itemIDString", "")
        if (
            id_str.startswith(("MATERIAL_", "POTION_", "FOOD_"))
            or id_str == "GIFT_MOON_CLOVE"
        ):
            item["itemQty"] = 999
            modified += 1

    out_path = args.output or args.input
    Path(out_path).write_text(
        json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Done — set itemQty to 999 for {modified} items in {out_path}")
