# NOTE: Real file I/O through pytest's tmp_path. No mocks.
import csv
import dataclasses
from pathlib import Path

import pytest

from io_handler.handler import PRE_DEFINED_HEADERS, IOHandler
from utils.types import ColumnData


def read_rows(file: Path):
    with Path(file).open("r", newline="") as csv_file:
        reader = csv.reader(csv_file)

        return list(reader)


def get_mock_column_data() -> ColumnData:
    return ColumnData(
        title=["Olio", "Cafe Pushkin", "Coffee House"],
        type=["Italian bistro", "Restaurant", "Coffee shop"],
        address=["Lenina st. 12", "Mira ave. 5", "Baumana st. 9"],
        rating=["4.9", "4.7", "4.3"],
    )


# write_csv_headers writes exactly PRE_DEFINED_HEADERS.
def test_write_csv_headers_writes_predefined_headers(handler) -> None:
    handler.write_csv_headers()

    assert read_rows(handler.output_path)[0] == PRE_DEFINED_HEADERS


# write_to_csv appends rows and puts the page number in the first column.
def test_write_to_csv_appends_rows(handler) -> None:
    mock_column_data = get_mock_column_data()

    handler.write_to_csv(8, mock_column_data)

    assert len(read_rows(handler.output_path)) == len(mock_column_data.title)


def test_write_to_csv_puts_page_number_first(handler) -> None:
    mock_page_number = 3

    mock_column_data: ColumnData = get_mock_column_data()

    handler.write_to_csv(mock_page_number, mock_column_data)

    assert read_rows(handler.output_path)[0][0] == str(mock_page_number)


# write_to_csv skips index 0 (range(1, len(...))), intended behavior is to not skip
def test_write_to_csv_skips_index_zero(handler) -> None:
    mock_column_data: ColumnData = get_mock_column_data()

    handler.write_to_csv(10, mock_column_data)

    first_row: list[str] = [
        "10",
        *[column[0] for column in dataclasses.asdict(mock_column_data).values()],
    ]

    assert read_rows(handler.output_path)[0] == first_row


# A second write_to_csv call appends rather than overwrites.
def test_write_to_csv_appends_on_repeated_calls(handler) -> None:
    data_to_append: ColumnData = ColumnData(
        title=["Level Kitchen&Bar", "Cheeseria", "Chirem"],
        type=["Resto-club", "Restaurant-creamery", "Tatar restaurant"],
        address=["Kremlin st. 21", "Rodina mall, Baumana st. 44", "Sheinkmana pr. 5"],
        rating=["5", "5", "4.8"],
    )

    mock_column_data: ColumnData = get_mock_column_data()

    # first write
    handler.write_to_csv(10, mock_column_data)

    # second write
    handler.write_to_csv(20, data_to_append)

    data_to_append_first_row: list[str] = [
        "20",
        *[column[0] for column in dataclasses.asdict(data_to_append).values()],
    ]

    written_rows = read_rows(handler.output_path)

    # the actual data which is being written is read for the first nth row
    # of the appended data
    written_first_row = written_rows[len(mock_column_data.title)]

    # row length is being checked as a quick direct assertion in addition to the row content
    # which is being appended
    assert written_first_row == data_to_append_first_row

    assert len(written_rows) == (len(mock_column_data.title) + len(data_to_append.title))


# write_snapshot overwrites the file on every call.
def test_write_snapshot_overwrites_previous_content(handler, load_fixture) -> None:
    first_write_content = load_fixture("page_1.html")
    handler.write_snapshot(first_write_content)

    handler.write_snapshot(load_fixture("page_2.html"))

    second_write: str = Path(handler.markup_path).read_text(encoding="utf-8")

    assert first_write_content != second_write


# The constructor raises ValueError for an empty markup_path.
def test_init_raises_value_error_for_empty_markup_path() -> None:
    with pytest.raises(ValueError):
        _handler = IOHandler(markup_path="", output_path=".")


# The constructor raises ValueError for an empty output_path.
def test_init_raises_value_error_for_empty_output_path() -> None:
    with pytest.raises(ValueError):
        _handler = IOHandler(output_path="")
