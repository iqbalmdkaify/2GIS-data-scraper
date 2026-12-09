import logging
from typing import Protocol, TypeAlias

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

NoSuchElement: TypeAlias = NoSuchElementException

log = logging.getLogger(__name__)

XPATHS = {
    "result_count": "(//span[@class='_1xhlznaa'])[1]",
    "scroll_container_primary": "(//div[@class='_15gu4wr'])[3]",
    "scroll_container_fallback": "(//div[@class='_15gu4wr'])[2]",
    "next_page_btn": "//div[@class='_5ocwns']//div[2]",
}


def get_default_chrome_options() -> Options:
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")

    return options


def get_default_chrome_service() -> Service:
    return webdriver.ChromeService()


class BrowserElement(Protocol):
    @property
    def text(self) -> str: ...
    def click(self) -> None: ...


class ExecutorProtocol(Protocol):
    """
    Every mock/fake executor has to follow this protocol
    """

    @property
    def page_source(self) -> str: ...
    def create_session(self) -> None: ...
    def quit_session(self) -> None: ...
    def navigate(self, url: str) -> None: ...
    def find(self, xpath: str) -> BrowserElement: ...
    def scroll_into_view(self, el: object) -> None: ...
    def wait(self, time: float) -> None: ...
    def click_element(self, element: BrowserElement) -> None: ...


# Currently, it only accepts Chrome Engine WebDriver
class Executor(ExecutorProtocol):
    def __init__(
        self,
        options: Options | None = None,
        service: Service | None = None,
    ) -> None:
        self._options = options if options is not None else get_default_chrome_options()
        self._service = service if service is not None else get_default_chrome_service()
        self.driver: WebDriver

    def create_session(self) -> None:
        self.driver = webdriver.Chrome(options=self._options, service=self._service)
        self.driver.maximize_window()
        log.debug("Chrome session started")

    @property
    def page_source(self) -> str:
        return self.driver.page_source

    def quit_session(self) -> None:
        self.driver.quit()
        log.debug("Chrome session terminated")

    def navigate(self, url: str) -> None:
        self.driver.get(url)

    def find(self, xpath: str) -> WebElement:
        return self.driver.find_element(By.XPATH, xpath)

    def scroll_into_view(self, el: object) -> None:
        self.driver.execute_script("arguments[0].scrollIntoView(false);", el)

    def wait(self, time: float) -> None:
        self.driver.implicitly_wait(time)

    def click_element(self, element: BrowserElement) -> None:
        element.click()


class _FakeElement:
    def __init__(self) -> None:
        self.text = "23"

    def click(self) -> None:
        pass


class NoOpExecutor:
    """
    Doesn't adheres to ExecutorProtocol since its for dry-run ONLY
    """

    def __init__(self) -> None:
        log.info("DRY RUN: no-op executor initialised")

    def create_session(self) -> None:
        log.debug("DRY RUN: create session")

    @property
    def page_source(self) -> str:
        return "<html></html>"

    def quit_session(self) -> None:
        log.debug("DRY RUN: quit session")

    def navigate(self, url: str) -> None:
        log.debug(f"DRY RUN: navigate → {url}")

    def find(self, xpath: str) -> _FakeElement:
        log.debug(f"DRY RUN: find {xpath}")
        return _FakeElement()

    def scroll_into_view(self, el: object) -> None:
        log.debug(f"DRY RUN: scroll into view on element {el}")

    def wait(self, time: float) -> None:
        log.debug(f"DRY RUN: wait {time}s skipped")

    def click_element(self, element: object) -> None:
        log.debug(f"DRY RUN: click element {element}")
