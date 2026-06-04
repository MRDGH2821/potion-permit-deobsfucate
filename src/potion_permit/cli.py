"""
CLI entry points for Potion Permit save utilities.

Registered as console_scripts in pyproject.toml:
  - ``ppd``           → top-level CLI with ``deobfuscate`` and ``max-qty`` subcommands
  - ``potion-rot``    → deobfuscate/obfuscate save files (backward compat)
  - ``max-qty``       → boost item quantities to 999 (backward compat)
"""

import json
import argparse
from pathlib import Path

from .cipher import rot39


# ── Shared helper ──────────────────────────────────────────────────────


def _load_json(path: str | Path) -> dict:
    """Load a JSON file, deobfuscating via ROT39 if the raw content isn't valid JSON."""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return json.loads(rot39(raw))


# ── deobfuscate ─────────────────────────────────────────────────────────


def build_deobfuscate_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``deobfuscate`` subcommand (or standalone)."""
    if subparser is not None:
        parser = subparser.add_parser(
            "deobfuscate",
            help="Deobfuscate/obfuscate a save file via ROT39",
            description="Convert between .rjson (obfuscated) and .json (readable) save files.",
            epilog="ROT39 is symmetric — the same command obfuscates and deobfuscates.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert between .rjson (obfuscated) and .json (readable) save files.",
            epilog="ROT39 is symmetric — the same command obfuscates and deobfuscates.",
        )
    parser.add_argument("input", help="Input save file (.rjson or .json)")
    parser.add_argument("-o", "--output", help="Output file path (optional)")
    return parser


def run_deobfuscate(args) -> None:
    """Execute the deobfuscate command."""
    data = Path(args.input).read_text(encoding="utf-8")
    result = rot39(data)

    if args.output:
        out_path = args.output
    else:
        ext = Path(args.input).suffix.lower()
        out_path = f"{args.input}.json" if ext == ".rjson" else f"{args.input}.rotated"

    Path(out_path).write_text(result, encoding="utf-8")
    print(f"Done — wrote {len(result)} bytes to {out_path}")


# ── max-qty ─────────────────────────────────────────────────────────────


def build_maxqty_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``max-qty`` subcommand (or standalone)."""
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
    build_maxqty_parser(sub)
    return parser


def ppd_main():
    """Top-level entry point for ``ppd`` (console_script)."""
    parser = build_ppd_parser()
    args = parser.parse_args()

    if args.command == "deobfuscate":
        run_deobfuscate(args)
    elif args.command == "max-qty":
        run_maxqty(args)


# ── Standalone entry points (backward compat) ───────────────────────────


def deobfuscate_main():
    """Standalone entry point for ``potion-rot``."""
    parser = build_deobfuscate_parser()
    run_deobfuscate(parser.parse_args())


def maxqty_main():
    """Standalone entry point for ``max-qty``."""
    parser = build_maxqty_parser()
    run_maxqty(parser.parse_args())
