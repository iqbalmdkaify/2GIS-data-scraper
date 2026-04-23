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
    service = webdriver.ChromeService()

    return service


class BrowserElement(Protocol):
    @property
    def text(self) -> str: ...
    def click(self) -> None: ...


class ExecutorProtocol(Protocol):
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
class Executor:
    def __init__(
        self,
        options: Options = get_default_chrome_options(),
        service: Service = get_default_chrome_service(),
    ) -> None:
        self._options = options
        self._service = service
        self.driver: WebDriver

    def create_session(self) -> None:
        self.driver = webdriver.Chrome(options=self._options, service=self._service)
        self.driver.maximize_window()
        logging.debug("CHROME SESSION STARTED")

    @property
    def page_source(self) -> str:
        return self.driver.page_source

    def quit_session(self) -> None:
        self.driver.quit()
        logging.debug("CHROME SESSION TERMINATED")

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
    def __init__(self) -> None:
        logging.debug("DRY RUN: NO-OP EXECUTOR INITIALISED")

    def create_session(self) -> None:
        logging.debug("DRY RUN: CREATE SESSION")

    @property
    def page_source(self) -> str:
        return "<html></html>"

    def quit_session(self) -> None:
        logging.info("DRY RUN: QUIT SESSION")

    def navigate(self, url: str) -> None:
        logging.info(f"DRY RUN: NAVIGATE → {url}")

    def find(self, xpath: str) -> _FakeElement:
        logging.info(f"DRY RUN: FIND {xpath}")
        return _FakeElement()

    def scroll_into_view(self, el: object) -> None:
        logging.info(f"DRY RUN: SCROLL INTO VIEW ON ELEMENT {el}")

    def wait(self, time: float) -> None:
        logging.info(f"DRY RUN: WAIT {time}s SKIPPED")

    def click_element(self, element: object) -> None:
        logging.info(f"DRY RUN: CLICK ELEMENT {element}")
