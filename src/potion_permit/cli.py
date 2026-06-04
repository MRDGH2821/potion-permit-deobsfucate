"""
CLI entry points for Potion Permit save utilities.

Registered as console_script in pyproject.toml:
  - ``ppd``  → top-level CLI with ``deobfuscate``, ``obfuscate``,
               and ``max-qty`` subcommands
"""

import json
import argparse
from pathlib import Path

from .cipher import rot39


# ── Shared helpers ──────────────────────────────────────────────────────


def _load_json(path: str | Path) -> dict:
    """Load a JSON file, deobfuscating via ROT39 if the raw content isn't valid JSON."""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return json.loads(rot39(raw))


def _rot_transform(input_path: str | Path, default_suffix: str) -> str:
    """Read a file, apply ROT39, write result, return output path."""
    data = Path(input_path).read_text(encoding="utf-8")
    result = rot39(data)
    out_path = f"{input_path}{default_suffix}"
    Path(out_path).write_text(result, encoding="utf-8")
    print(f"Done — wrote {len(result)} bytes to {out_path}")
    return out_path


# ── deobfuscate ─────────────────────────────────────────────────────────


def build_deobfuscate_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``deobfuscate`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "deobfuscate",
            help="Decode a .rjson file to readable JSON",
            description="Convert an obfuscated .rjson file into readable JSON.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert an obfuscated .rjson file into readable JSON.",
        )
    parser.add_argument("input", help="Obfuscated save file (.rjson)")
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: <input>.json)",
    )
    return parser


def run_deobfuscate(args) -> None:
    """Execute the deobfuscate command."""
    if args.output:
        data = Path(args.input).read_text(encoding="utf-8")
        result = rot39(data)
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"Done — wrote {len(result)} bytes to {args.output}")
    else:
        _rot_transform(args.input, ".json")


# ── obfuscate ───────────────────────────────────────────────────────────


def build_obfuscate_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``obfuscate`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "obfuscate",
            help="Encode a JSON save file to .rjson",
            description="Convert a readable JSON save file into an obfuscated .rjson file.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert a readable JSON save file into an obfuscated .rjson file.",
        )
    parser.add_argument("input", help="Readable save file (.json)")
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: <input>.rjson)",
    )
    return parser


def run_obfuscate(args) -> None:
    """Execute the obfuscate command."""
    if args.output:
        data = Path(args.input).read_text(encoding="utf-8")
        result = rot39(data)
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"Done — wrote {len(result)} bytes to {args.output}")
    else:
        _rot_transform(args.input, ".rjson")


# ── max-qty ─────────────────────────────────────────────────────────────


def build_maxqty_parser(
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


def run_maxqty(args) -> None:
    """Execute the max-qty command."""
    data = _load_json(args.input)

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


# ── Top-level dispatch (ppd) ────────────────────────────────────────────


def build_ppd_parser() -> argparse.ArgumentParser:
    """Build the top-level ``ppd`` argparser with subcommands."""
    parser = argparse.ArgumentParser(
        prog="ppd",
        description="Potion Permit save-file utilities",
        epilog="Use ``%(prog)s <command> --help`` for subcommand details.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    build_deobfuscate_parser(sub)
    build_obfuscate_parser(sub)
    build_maxqty_parser(sub)
    return parser


def ppd_main():
    """Top-level entry point for ``ppd`` (console_script)."""
    parser = build_ppd_parser()
    args = parser.parse_args()

    if args.command == "deobfuscate":
        run_deobfuscate(args)
    elif args.command == "obfuscate":
        run_obfuscate(args)
    elif args.command == "max-qty":
        run_maxqty(args)
