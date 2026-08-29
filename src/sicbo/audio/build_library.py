"""Script to generate the TTS audio library from the phrase list.

Run once to build all audio files:
    python -m sicbo.audio.build_library

All audio must be generated BEFORE deployment — no runtime TTS calls.
"""
from __future__ import annotations

# Implementation: milestone 12
