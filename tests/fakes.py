from utils import ColumnData


class FakeElement:
    text: str = ""

    def click(self) -> None:
        pass


class FakeExecutor:
    def __init__(self, page_sources: list[str]) -> None:
        self._page_sources = list(page_sources)
        self.calls: list = []

    def create_session(self) -> None:
        self.calls.append("create_session")

    def quit_session(self) -> None:
        self.calls.append("quit_session")

    def navigate(self, url: str) -> None:
        self.calls.append(("navigate", url))

    def find(self, xpath: str) -> FakeElement:
        self.calls.append(("find", xpath))
        return FakeElement()

    def click_element(self, element: object) -> None:
        self.calls.append("click_element")

    def scroll_into_view(self, el: object) -> None:
        self.calls.append("scroll_into_view")

    def wait(self, time: float) -> None:
        self.calls.append(("wait", time))

    @property
    def page_source(self) -> str:
        return self._page_sources.pop(0)


class FakeIOHandler:
    def __init__(self) -> None:
        self.written_rows: list[ColumnData] = []
        self.headers_written: bool = False

    def write_csv_headers(self) -> None:
        self.headers_written = True

    def write_to_csv(self, page_number: int, data: ColumnData) -> None:
        self.written_rows.append(data)

    def write_to_file(self, content: str) -> None:
        pass
