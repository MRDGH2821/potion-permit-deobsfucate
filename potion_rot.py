#!/usr/bin/env python3
"""
Thin CLI wrapper — delegates to ``potion_permit.cli:rot_main``.

Run directly::

    python potion_rot.py GameSave1.rjson
    uv run potion_rot.py GameSave1.rjson

Or via the installed console_script::

    uv run potion-rot GameSave1.rjson
"""

from potion_permit.cli import rot_main

if __name__ == "__main__":
    rot_main()
