"""Bet types, tier classification, and probability tables.

All 216 equally-likely outcomes of three fair dice are enumerated here.
Unit tests in tests/test_rules.py exhaustively verify the counts.

DO NOT modify the tier boundaries or upgrade logic without updating CLAUDE.md mục 5.
"""
from __future__ import annotations

from enum import Enum


class BetChoice(str, Enum):
    TAI = "TAI"       # Total 11-17, not a triplet (105 combinations)
    XIU = "XIU"       # Total 4-10, not a triplet  (105 combinations)
    BO_BA = "BO_BA"   # Any triplet                  (6 combinations)


class Tier(str, Enum):
    DAC_BIET = "DAC_BIET"       # Any triplet           — 6 / 216
    NHAT = "NHAT"               # Total 4 or 17         — 6 / 216
    NHI = "NHI"                 # Total 5-6 or 15-16   — 30 / 216
    KHUYEN_KHICH = "KHUYEN_KHICH"  # Total 7-14        — 174 / 216

    def upgrade(self) -> "Tier":
        """Return the next tier up (capped at DAC_BIET)."""
        order = [Tier.KHUYEN_KHICH, Tier.NHI, Tier.NHAT, Tier.DAC_BIET]
        idx = order.index(self)
        return order[min(idx + 1, len(order) - 1)]


# Implementation: milestone 2
