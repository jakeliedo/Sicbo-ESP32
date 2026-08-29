"""Dice detection pipeline: frame → DiceReading or DetectionError."""
from __future__ import annotations

# Implementation: milestone 9
# Pipeline steps (all thresholds read from config, never hardcoded here):
#   1. Wait for frame stability (frame-diff below threshold for ~500 ms)
#   2. cv2.undistort using saved calibration matrix
#   3. Crop ROI
#   4. Grayscale + Otsu adaptive threshold (mandatory — camera can't lock exposure over USB)
#   5. connectedComponentsWithStats → must find exactly 3 blobs
#   6. Per blob: invert, find pip blobs by area + circularity → count pips (1–6)
#   7. Require 3 consecutive frames with identical reading before returning DiceReading
