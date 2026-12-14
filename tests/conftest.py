from pathlib import Path

import pytest

from io_handler.handler import IOHandler

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def handler(tmp_path):
    return IOHandler(tmp_path / "out.csv", markup_path=tmp_path / "snapshot.html")


@pytest.fixture
def load_fixture():
    def _load(name: str) -> str:
        return (FIXTURES_DIR / name).read_text(encoding="utf-8")

    return _load


@pytest.fixture(autouse=True)
def fake_sleep(request, monkeypatch) -> None:
    if "live" in request.keywords:
        return
    monkeypatch.setattr("time.sleep", lambda *_: None)
