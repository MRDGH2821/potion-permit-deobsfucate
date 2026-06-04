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


def _rot_transform_file(input_path: Path, output_path: Path) -> None:
    """Read a file, apply ROT39, write result to output_path."""
    data = input_path.read_text(encoding="utf-8")
    result = rot39(data)
    output_path.write_text(result, encoding="utf-8")
    print(f"  {input_path.name} → {output_path}")


# ── deobfuscate ─────────────────────────────────────────────────────────


def build_deobfuscate_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``deobfuscate`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "deobfuscate",
            help="Decode .rjson files to readable JSON",
            description="Convert obfuscated .rjson files into readable JSON. "
            "With no arguments, processes all .rjson files from input/ into deobfuscated/.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert obfuscated .rjson files into readable JSON. "
            "With no arguments, processes all .rjson files from input/ into deobfuscated/.",
        )
    parser.add_argument(
        "input",
        nargs="?",
        help="Obfuscated save file (.rjson). If omitted, batch-processes all .rjson files "
        "from input/ into deobfuscated/.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: <input>.json, or deobfuscated/ for batch mode)",
    )
    return parser


def run_deobfuscate(args) -> None:
    """Execute the deobfuscate command."""
    # Batch mode — no input file given
    if args.input is None:
        src_dir = Path("input")
        dst_dir = Path("deobfuscated")
        if not src_dir.is_dir():
            print(f"Error: '{src_dir}/' directory not found in {Path.cwd()}")
            raise SystemExit(1)
        dst_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(src_dir.glob("*.rjson"))
        if not files:
            print(f"No .rjson files found in '{src_dir}/'")
            return
        print(f"Deobfuscating {len(files)} file(s) from '{src_dir}/' → '{dst_dir}/':")
        for src in files:
            dst = dst_dir / src.with_suffix(".json").name
            _rot_transform_file(src, dst)
        return

    # Single file mode
    if args.output:
        _rot_transform_file(Path(args.input), Path(args.output))
    else:
        dst = Path(f"{args.input}.json")
        _rot_transform_file(Path(args.input), dst)


# ── obfuscate ───────────────────────────────────────────────────────────


def build_obfuscate_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``obfuscate`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "obfuscate",
            help="Encode JSON save files to .rjson",
            description="Convert readable JSON save files into obfuscated .rjson files. "
            "With no arguments, processes all .json files from deobfuscated/ into obfuscated/.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert readable JSON save files into obfuscated .rjson files. "
            "With no arguments, processes all .json files from deobfuscated/ into obfuscated/.",
        )
    parser.add_argument(
        "input",
        nargs="?",
        help="Readable save file (.json). If omitted, batch-processes all .json files "
        "from deobfuscated/ into obfuscated/.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: <input>.rjson, or obfuscated/ for batch mode)",
    )
    return parser


def run_obfuscate(args) -> None:
    """Execute the obfuscate command."""
    # Batch mode — no input file given
    if args.input is None:
        src_dir = Path("deobfuscated")
        dst_dir = Path("obfuscated")
        if not src_dir.is_dir():
            print(f"Error: '{src_dir}/' directory not found in {Path.cwd()}")
            raise SystemExit(1)
        dst_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(src_dir.glob("*.json"))
        if not files:
            print(f"No .json files found in '{src_dir}/'")
            return
        print(f"Obfuscating {len(files)} file(s) from '{src_dir}/' → '{dst_dir}/':")
        for src in files:
            dst = dst_dir / src.with_suffix(".rjson").name
            _rot_transform_file(src, dst)
        return

    # Single file mode
    dst = Path(args.output) if args.output else Path(f"{args.input}.rjson")
    _rot_transform_file(Path(args.input), dst)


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
