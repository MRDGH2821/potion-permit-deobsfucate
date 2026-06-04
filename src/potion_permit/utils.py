"""Shared helpers for file I/O and ROT39 transformations."""

import json
from pathlib import Path

from .cipher import rot39


def load_json(path: str | Path) -> dict:
    """Load a JSON file, deobfuscating via ROT39 if the raw content isn't valid JSON."""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return json.loads(rot39(raw))


def rot_transform_file(input_path: Path, output_path: Path) -> None:
    """Read a file, apply ROT39, write result to output_path."""
    data = input_path.read_text(encoding="utf-8")
    result = rot39(data)
    output_path.write_text(result, encoding="utf-8")
    print(f"  {input_path.name} → {output_path}")
