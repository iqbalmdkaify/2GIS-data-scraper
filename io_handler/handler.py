import csv
import logging
from typing import Protocol

from ioconfig import TMP_FILE_LOC, normalize_path
from utils import ColumnData


class IOHandlerProtocol(Protocol):
    def write_csv_headers(self) -> None: ...
    def write_to_csv(self, page_number: int, data: ColumnData) -> None: ...
    def write_to_file(self, content: str) -> None: ...

HEADERS = ["title", "type", "address", "rating"]


def _write_csv_headers(file_path: str) -> None:
    with open(file_path, "w", encoding="utf-8", newline="") as f:
        csv_writer = csv.DictWriter(f, fieldnames=HEADERS)
        csv_writer.writeheader()


def _write_to_csv(page_number: int, data: ColumnData, file_path: str) -> None:
    with open(file_path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)

        for m in range(1, len(data.title)):
            writer.writerow(
                [data.title[m], data.type[m], data.address[m], data.rating[m]]
            )

    logging.info(f"PAGE {page_number} WRITTEN TO CSV")


def _write_to_file(file_path: str, content: str) -> None:
    with open(file_path, "w", encoding="utf-8") as writable_file:
        writable_file.write(content)


class IOHandler:
    def __init__(
        self,
        output_path: str,
        markup_path: str = TMP_FILE_LOC,
    ) -> None:
        self.output_path = output_path
        self.markup_path = normalize_path(markup_path)

    def write_csv_headers(self) -> None:
        _write_csv_headers(self.output_path)

    def write_to_csv(self, page_number: int, data: ColumnData) -> None:
        _write_to_csv(page_number, data, self.output_path)

    def write_to_file(self, content: str) -> None:
        _write_to_file(self.markup_path, content)
