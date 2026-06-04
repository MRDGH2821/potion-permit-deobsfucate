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
            "With no arguments, processes all source directories (deobfuscated/, input/) "
            "into max/obfuscated/ and max/input/ respectively.",
        )
    else:
        parser = argparse.ArgumentParser(
            description="Convert readable JSON save files back to obfuscated .rjson. "
            "With no arguments, processes all source directories (deobfuscated/, input/) "
            "into max/obfuscated/ and max/input/ respectively.",
        )
    parser.add_argument(
        "input",
        nargs="?",
        help="Save file to process. If omitted, batch-processes all source "
        "directories into max/.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: <input>.rjson, or max/ for batch mode)",
    )
    return parser


def run(args) -> None:
    """Execute the obfuscate command."""

    def _batch(src_dir: str, dst_dir: str, glob_pattern: str, out_suffix: str) -> None:
        src = Path(src_dir)
        dst = Path(dst_dir)
        if not src.is_dir():
            return
        files = sorted(src.glob(glob_pattern))
        if not files:
            return
        dst.mkdir(parents=True, exist_ok=True)
        for f in files:
            out = dst / f.with_suffix(out_suffix).name
            rot_transform_file(f, out)

    if args.input is None:
        _batch("deobfuscated", "max/obfuscated", "*.json", ".rjson")
        _batch("input", "max/input", "*.rjson", ".json")
        return

    dst = Path(args.output) if args.output else Path(f"{args.input}.rjson")
    rot_transform_file(Path(args.input), dst)
