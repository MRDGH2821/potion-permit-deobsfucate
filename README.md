# Potion Permit Deobfuscator

[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/refs/heads/master/img/badge/black-badge.json)](https://github.com/copier-org/copier)

Tools for deobfuscating and editing **Potion Permit** save files.

## Project structure

```
src/potion_permit/          # Python package
├── __init__.py
├── cipher.py               # ROT39 cipher implementation
└── cli.py                  # CLI entry points (rot, max-qty)
potion_rot.py               # thin wrapper — ``uv run potion_rot.py …``
max_qty.py                  # thin wrapper — ``uv run max_qty.py …``
tests/
├── __init__.py
└── test_cipher.py          # ROT39 tests
input/                      # original .rjson save files
deobfuscated/               # deobfuscated .json save files
```

## Usage

### Deobfuscate / obfuscate (ROT39)

```bash
uv run potion_rot.py input/GameSave1.rjson             # → input/GameSave1.rjson.json
uv run potion_rot.py deobfuscated/GameSave1.rjson.json # obfuscates → .rjson.rotated
uv run potion-rot input/GameSave1.rjson                # same via console_script
```

### Max out item quantities

Sets `itemQty` to 999 on all `MATERIAL_`, `POTION_`, `FOOD_`, and `GIFT_MOON_CLOVE` items:

```bash
uv run max_qty.py input/GameSave1.rjson             # deobfuscates, modifies, writes back
uv run max_qty.py deobfuscated/GameSave1.rjson.json # already deobfuscated
uv run max-qty input/GameSave1.rjson                # same via console_script
```

## Tests

```bash
uv run pytest
```

## How ROT39 works

The cipher uses a 78-character key. Each character is replaced by the one 39
positions ahead (wrapping around). Since 39 + 39 = 78 ≡ 0 (mod 78), the same
operation both encodes and decodes.
