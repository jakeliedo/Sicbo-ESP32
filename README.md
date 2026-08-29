# Sic Bo Mini Promotion Machine

Promotion game machine for casino floor. Physical dice shaken in a sealed chamber, camera reads the result, PC handles all game logic and UI.

See `CLAUDE.md` for full project context and constraints.
See `docs/hardware-spec.md` for hardware specifications.

## Quick start (simulator mode — no hardware needed)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\pip install -e ".[dev]"
# Linux:
.venv/bin/pip install -e ".[dev]"

# Copy and edit config
copy config\config.example.yaml config\config.yaml

# Run in simulator mode
python -m sicbo.main --simulate
```

## Run tests

```bash
pytest
pytest tests/test_rules.py -v
```
