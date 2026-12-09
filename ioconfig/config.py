import logging
import os

logger = logging.getLogger(__name__)

_PROJECT_ROOT: str = os.path.normcase(os.getcwd())

TMP_FILE_LOC: str = os.path.join(_PROJECT_ROOT, "tmp", "temp.txt")


def normalize_path(path: str | None) -> str:
    if not path:
        raise ValueError(f"INVALID PATH {path}")

    # e.g. "C:/Data/Raw.csv" -> "c:\\data\\raw.csv" on Windows; unchanged on macOS/Linux
    return os.path.normcase(path)


def _make_dir(dir_path: str | None) -> str:
    if dir_path is None:
        raise ValueError("INVALID DIR_PATH")

    normed: str = normalize_path(dir_path)

    if os.path.exists(normed):
        logger.debug(f"Directory exists: {dir_path}")
    else:
        os.makedirs(normed, exist_ok=True)

    return normed


_DATA_DIR: str = _make_dir(os.path.join(_PROJECT_ROOT, "data"))

OUTPUT_FILE_LOC: str = os.path.join(_DATA_DIR, "raw.csv")
