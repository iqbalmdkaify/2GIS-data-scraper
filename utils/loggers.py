import logging
import sys

DEFAULT_LOG_LEVEL = logging.INFO


def parse_log_level(value: str) -> int:
    log_value = value.upper()

    levels = logging.getLevelNamesMapping()

    level = levels.get(log_value)

    if level is None:
        print(
            f"warning: invalid log level {value!r}, using INFO. Choose from {sorted(levels)}",
            file=sys.stderr,
        )

        # fallback level
        return DEFAULT_LOG_LEVEL

    return level


# Use the logger level or above the provided level int
def initiate_logger(level: int) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        force=True,
    )
