"""Obfuscation operations: readable JSON → .rjson."""

import argparse
from pathlib import Path

from .utils import rot_transform_file


def build_parser(
    subparser: argparse._SubParsersAction | None = None,
) -> argparse.ArgumentParser:
    """Build argparser for the ``obfuscate`` subcommand."""
    if subparser is not None:
        parser = subparser.add_parser(
            "obfuscate",
            help="Encode save files to .rjson format",
            description="Convert readable JSON save files back to obfuscated .rjson. "
            "With no arguments, processes all .json files from deobfuscated/ into obfuscated/.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert readable JSON save files back to obfuscated .rjson. "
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


def run(args) -> None:
    """Execute the obfuscate command."""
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
            rot_transform_file(src, dst)
        return

    dst = Path(args.output) if args.output else Path(f"{args.input}.rjson")
    rot_transform_file(Path(args.input), dst)
