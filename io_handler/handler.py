import csv
import logging
from pathlib import Path
from typing import Protocol

from ioconfig import TMP_FILE_LOC, normalize_path
from utils import ColumnData

log = logging.getLogger(__name__)


class IOHandlerProtocol(Protocol):
    """
    Every mock/fake io-handler will follow this protocol
    """

    def write_csv_headers(self) -> None: ...
    def write_to_csv(self, page_number: int, data: ColumnData) -> None: ...
    def write_snapshot(self, content: str) -> None: ...


PRE_DEFINED_HEADERS = ["page", "title", "type", "address", "rating"]


def _write_csv_headers(file_path: str) -> None:
    with Path(file_path).open("w", encoding="utf-8", newline="") as f:
        csv_writer = csv.DictWriter(f, fieldnames=PRE_DEFINED_HEADERS)
        csv_writer.writeheader()


def _write_to_csv(page_number: int, data: ColumnData, file_path: str) -> None:
    with Path(file_path).open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)

        for m in range(0, len(data.title)):
            writer.writerow(
                [page_number, data.title[m], data.type[m], data.address[m], data.rating[m]]
            )

    log.debug(f"page {page_number} written to csv")


def _write_to_file(file_path: str, content: str) -> None:
    """
    The file is auto-flushed after every write 'w'
    """
    with Path(file_path).open("w", encoding="utf-8") as writable_file:
        writable_file.write(content)


class IOHandler(IOHandlerProtocol):
    def __init__(
        self,
        output_path: str,
        markup_path: str = TMP_FILE_LOC,
    ) -> None:
        # validate the paths passed
        self._validate_paths(output_path, markup_path)

        self.output_path = output_path
        self.markup_path = normalize_path(markup_path)

    def _validate_paths(self, output_path: str, markup_path: str) -> None:
        if output_path == "" or markup_path == "":
            raise ValueError

    def write_csv_headers(self) -> None:
        """
        Uses pre-defined HEADERS for csv, based on the shape of the data
        """
        _write_csv_headers(self.output_path)

    def write_to_csv(self, page_number: int, data: ColumnData) -> None:
        """
        Writes data to csv with the page being recorded
        """
        _write_to_csv(page_number, data, self.output_path)

    def write_snapshot(self, content: str) -> None:
        """
        Takes the page snapshot and writing it to tmp file
        """
        _write_to_file(self.markup_path, content)
