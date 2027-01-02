"""Run the core Bluestock data pipeline and advanced analytics in sequence.

Usage from the project root:
    python scripts/run_pipeline.py

Live NAV fetching is intentionally not automatic. Use run_scheduled_etl.py
when an internet-connected live NAV refresh is required.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Callable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.compute_metrics import calculate_metrics
from scripts.etl_pipeline import run_etl

LOGGER = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Execute ETL followed by the advanced analytics report generation."""
    LOGGER.info("Starting master Bluestock pipeline")
    steps: list[tuple[str, Callable[[], object]]] = [
        ("ETL and SQLite loading", run_etl),
        ("Advanced metrics and charts", calculate_metrics),
    ]

    for step_name, step_function in steps:
        LOGGER.info("Starting step: %s", step_name)
        step_function()
        LOGGER.info("Completed step: %s", step_name)

    LOGGER.info("Master pipeline completed successfully")


def main() -> None:
    """Configure logging and execute the master pipeline."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(PROJECT_ROOT / "logs" / "run_pipeline.log", encoding="utf-8"),
        ],
    )
    run_pipeline()


if __name__ == "__main__":
    (PROJECT_ROOT / "logs").mkdir(parents=True, exist_ok=True)
    main()
