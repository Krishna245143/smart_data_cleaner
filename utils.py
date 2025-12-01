import json
import logging
import sys
from datetime import datetime
from pathlib import Path


def setup_logger(output_dir: Path) -> logging.Logger:
    """
    Create a logger that logs both to file and console.
    """
    log_file = output_dir / "logs.txt"

    logger = logging.getLogger("SmartDataCleanerLogger")
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers
    if not logger.handlers:
        file_handler = logging.FileHandler(log_file, mode='w')
        console_handler = logging.StreamHandler(sys.stdout)

        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )

        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


def save_json(path: Path, data: dict):
    """
    Save a dictionary as pretty JSON.
    """
    with open(path, "w") as f:
        json.dump(data, f, indent=4)


def ensure_dir(path: Path):
    """Create directory if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)


def timestamp() -> str:
    """Return current timestamp string."""
    return datetime.now().isoformat()
