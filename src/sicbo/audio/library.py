"""Audio clip index and random-variant picker. All clips are pre-rendered files."""
from __future__ import annotations

# Implementation: milestone 12
# Rules:
# - Never call TTS at runtime — all audio is files rendered ahead of time.
# - Each frequently-heard phrase must have 3+ variants; pick randomly to avoid repetition.
