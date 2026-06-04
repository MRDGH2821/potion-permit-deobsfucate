#!/usr/bin/env python3
"""
Thin CLI wrapper — delegates to ``potion_permit.cli:maxqty_main``.

Run directly::

    python max_qty.py GameSave1.rjson
    uv run max_qty.py GameSave1.rjson

Or via the installed console_script::

    uv run max-qty GameSave1.rjson
"""

from potion_permit.cli import maxqty_main

if __name__ == "__main__":
    maxqty_main()
