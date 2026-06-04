"""Deobfuscation operations: .rjson → readable JSON."""

import argparse
from pathlib import Path

from .utils import rot_transform_file


def build_parser(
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


def run(args) -> None:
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
            rot_transform_file(src, dst)
        return

    # Single file mode
    if args.output:
        rot_transform_file(Path(args.input), Path(args.output))
    else:
        rot_transform_file(Path(args.input), Path(f"{args.input}.json"))
