"""Application configuration loaded from YAML + environment overrides."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class VisionConfig(BaseModel):
    camera_index: int = 0
    capture_width: int = 1920
    capture_height: int = 1080
    capture_fps: int = 30

    roi_x: int = 600
    roi_y: int = 200
    roi_w: int = 720
    roi_h: int = 680

    stability_threshold: float = 5.0
    stability_duration_ms: int = 500

    min_dice_area_px: int = 40000
    max_dice_area_px: int = 90000
    min_dice_aspect: float = 0.75
    max_dice_aspect: float = 1.33

    min_pip_area_px: int = 1500
    max_pip_area_px: int = 8000
    min_pip_circularity: float = 0.60

    confirm_frames: int = 3

    calibration_file: Path = Path("config/calibration.npz")
    fixtures_dir: Path = Path("tests/fixtures")


class HardwareConfig(BaseModel):
    serial_port: str = "COM1"
    serial_baud: int = 115200
    heartbeat_interval_s: float = 1.0
    heartbeat_timeout_s: float = 3.0
    max_reshake_count: int = 5


class DatabaseConfig(BaseModel):
    path: Path = Path("sicbo.db")
    image_retention_days: int = 90


class AppConfig(BaseModel):
    simulate: bool = False
    data_dir: Path = Path("data")
    prizes_file: Path = Path("config/prizes.yaml")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    web_host: str = "127.0.0.1"
    web_port: int = 8000

    vision: VisionConfig = Field(default_factory=VisionConfig)
    hardware: HardwareConfig = Field(default_factory=HardwareConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)

    @property
    def db_path(self) -> Path:
        p = self.database.path
        if p.is_absolute():
            return p
        return self.data_dir / p


def load_config(config_path: Path | None = None, simulate: bool = False) -> AppConfig:
    """Load config from YAML file, fall back to defaults if file not found."""
    raw: dict[object, object] = {}

    if config_path is not None and config_path.exists():
        with config_path.open("r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
        logger.info("Loaded config from %s", config_path)
    else:
        logger.info("No config file found — using defaults")

    cfg = AppConfig.model_validate(raw)

    # CLI flag overrides file
    if simulate:
        cfg = cfg.model_copy(update={"simulate": True})

    return cfg
