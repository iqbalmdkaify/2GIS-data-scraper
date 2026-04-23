from pathlib import Path

from parser.bs_parser import get_structured_data

FIXTURES = Path(__file__).parent / "fixtures"


def test_parser_extracts_structured_data():
    html = (FIXTURES / "page_1.html").read_text()
    result = get_structured_data(html)

    assert len(result.title) > 0
    assert len(result.title) == len(result.address)
    assert len(result.title) == len(result.type)
    assert len(result.title) == len(result.rating)
    assert all(v is not None for v in result.title)
