"""Game state machine."""
from __future__ import annotations

# Implementation: milestone 5
# States: IDLE → READY → BET_PLACED → SHAKING → READING → RESULT → (loop or IDLE)
# Special: RESHAKE (no credit deducted), FAULT (any state on LID_OPEN or lost heartbeat)
