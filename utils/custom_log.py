import re
from pathlib import Path
from datetime import datetime
from typing import Any

from loguru import logger

from config.settings import settings


def log(log_file_name: str, **fields: Any) -> None:

    if not settings.LOG_PATH:
        logger.warning("No log path configured.")
        return

    if (
        not log_file_name
        or Path(log_file_name).name != log_file_name
        or log_file_name in {".", ".."}
    ):
        raise ValueError("Invalid log filename.")

    now = datetime.now().astimezone()

    log_dir = Path(settings.LOG_PATH) / now.strftime("%y%m") / now.strftime("%y%m%d")

    file_path = log_dir / log_file_name

    def sanitize(value: Any) -> str:
        return re.sub(r"[\r\n\t]+", " ", str(value))

    try:
        log_dir.mkdir(parents=True, exist_ok=True)

        log_fields = [
            f"{key}:{sanitize(value)}" for key, value in sorted(fields.items())
        ]

        timestamp = now.strftime("%Y-%m-%d %H:%M:%S %z")

        message = "\t".join(
            [
                timestamp,
                *log_fields,
            ]
        )

        with file_path.open(
            mode="a",
            encoding="utf-8",
        ) as file:
            file.write(message + "\n")

    except OSError:
        logger.exception(
            "Failed to write activity log: {}",
            file_path,
        )
