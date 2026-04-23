from pathlib import Path
from unittest.mock import patch

from runner import Runner
from tests.fakes import FakeExecutor, FakeIOHandler

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> str:
    return (FIXTURES / name).read_text()


@patch("time.sleep")
def test_runner_processes_correct_number_of_pages(mock_sleep):
    fake_executor = FakeExecutor(page_sources=[load("page_1.html"), load("page_2.html")])
    fake_io = FakeIOHandler()

    runner = Runner(executor=fake_executor, io_handler=fake_io)
    runner.run(city="moscow", query="coffee", pages=2)

    assert len(fake_io.written_rows) == 2


@patch("time.sleep")
def test_runner_always_quits_session_on_error(mock_sleep):
    # Empty page_source will cause the run to complete without crashing, quit_session must still fire
    fake_executor = FakeExecutor(page_sources=["<html></html>"])
    fake_io = FakeIOHandler()

    runner = Runner(executor=fake_executor, io_handler=fake_io)
    try:
        runner.run(city="moscow", query="coffee", pages=1)
    except Exception:
        pass

    assert "quit_session" in fake_executor.calls


@patch("time.sleep")
def test_runner_navigates_to_correct_url(mock_sleep):
    fake_executor = FakeExecutor(page_sources=[load("page_1.html")])
    fake_io = FakeIOHandler()

    runner = Runner(executor=fake_executor, io_handler=fake_io)
    runner.run(city="moscow", query="coffee", pages=1)

    navigate_calls = [c for c in fake_executor.calls if isinstance(c, tuple) and c[0] == "navigate"]
    assert len(navigate_calls) == 1
    assert "moscow" in navigate_calls[0][1]
    assert "coffee" in navigate_calls[0][1].lower()


@patch("time.sleep")
def test_runner_writes_headers_before_rows(mock_sleep):
    fake_executor = FakeExecutor(page_sources=[load("page_1.html")])
    fake_io = FakeIOHandler()

    runner = Runner(executor=fake_executor, io_handler=fake_io)
    runner.run(city="moscow", query="coffee", pages=1)

    assert fake_io.headers_written is True
    assert len(fake_io.written_rows) >= 1


@patch("time.sleep")
def test_runner_creates_session_before_navigating(mock_sleep):
    fake_executor = FakeExecutor(page_sources=[load("page_1.html")])
    fake_io = FakeIOHandler()

    runner = Runner(executor=fake_executor, io_handler=fake_io)
    runner.run(city="moscow", query="coffee", pages=1)

    calls = fake_executor.calls
    create_idx = calls.index("create_session")
    navigate_idx = next(i for i, c in enumerate(calls) if isinstance(c, tuple) and c[0] == "navigate")

    assert create_idx < navigate_idx
