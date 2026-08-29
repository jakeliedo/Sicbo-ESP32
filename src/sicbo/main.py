"""Entrypoint — wires together all subsystems and starts the server."""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from sicbo.config import AppConfig, load_config

logger = logging.getLogger(__name__)


def _setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sic Bo Mini Promotion Machine")
    parser.add_argument("--config", type=Path, default=None, help="Path to config.yaml")
    parser.add_argument(
        "--simulate",
        action="store_true",
        default=False,
        help="Run in simulator mode (no hardware required)",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    cfg: AppConfig = load_config(config_path=args.config, simulate=args.simulate)
    _setup_logging(cfg.log_level)

    logger.info(
        "Starting Sic Bo Mini — simulate=%s data_dir=%s", cfg.simulate, cfg.data_dir
    )

    cfg.data_dir.mkdir(parents=True, exist_ok=True)

    if cfg.simulate:
        logger.info("SIMULATOR MODE — no physical hardware required")

    # TODO: boot subsystems (DB, hardware, vision, web) once implemented
    logger.info("Subsystems not yet implemented — scaffold only")
    sys.exit(0)


if __name__ == "__main__":
    main()
