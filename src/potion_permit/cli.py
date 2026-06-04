"""
CLI dispatch for Potion Permit save utilities.

Registered as console_script in pyproject.toml:
  - ``ppd``  → top-level CLI with ``deobfuscate``, ``obfuscate``,
               and ``max-qty`` subcommands

Each subcommand is implemented in its own module under ``potion_permit/``.
"""

import argparse

from . import deobfuscate, obfuscate, max_qty


def build_ppd_parser() -> argparse.ArgumentParser:
    """Build the top-level ``ppd`` argparser with subcommands."""
    parser = argparse.ArgumentParser(
        prog="ppd",
        description="Potion Permit save-file utilities",
        epilog="Use ``%(prog)s <command> --help`` for subcommand details.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    deobfuscate.build_parser(sub)
    obfuscate.build_parser(sub)
    max_qty.build_parser(sub)
    return parser


def ppd_main():
    """Top-level entry point for ``ppd`` (console_script)."""
    parser = build_ppd_parser()
    args = parser.parse_args()

    if args.command == "deobfuscate":
        deobfuscate.run(args)
    elif args.command == "obfuscate":
        obfuscate.run(args)
    elif args.command == "max-qty":
        max_qty.run(args)
