import logging
import time

from executor import XPATHS, ExecutorProtocol
from executor.executor import NoSuchElement
from io_handler import IOHandlerProtocol
from parser.bs_parser import get_structured_data
from utils import build_search_query

log = logging.getLogger(__name__)


class Runner:
    def __init__(
        self,
        executor: ExecutorProtocol,
        io_handler: IOHandlerProtocol,
    ) -> None:
        self.executor = executor
        self.io_handler = io_handler

    def run(self, city: str, query: str, for_page: int | None = None) -> None:
        """
        Args:
            city: City to search in.
            query: Search term.
            for_page: Exact page number to scrape, if known. None scrapes all pages.
        """
        search_url = build_search_query(city_name=city, query=query)

        ex = self.executor
        ex.create_session()
        ex.navigate(url=search_url)

        # NOTE: 40s gives slow connections enough time; lower if your network is fast
        ex.wait(time=40)
        page_scoped: bool = False

        # Scope the map data to a specific page num OR all the pages (default, intended)

        page_count_element = ex.find(XPATHS["result_count"])

        # FIXME: Tweak the formula to get the correct total count
        num_of_pages = (int(page_count_element.text) // 12) + 3
        log.info(f"Total pages to scrape: {num_of_pages - 1}")

        if for_page is not None:
            # Scoped (skips all the other pages)
            page_scoped = True
            log.info(f"Page to scoped scrape: {for_page}")

        self.io_handler.write_csv_headers()

        # Both must be bound before the try block to remain accessible in except/finally
        scroll_container = None
        page = 0

        try:
            try:
                scroll_container = ex.find(XPATHS["scroll_container_primary"])
            except NoSuchElement:
                scroll_container = ex.find(XPATHS["scroll_container_fallback"])

            for page in range(1, num_of_pages):
                if page_scoped and page != for_page:
                    continue
                html = ex.page_source

                # Snapshot saved for debugging only — not used by the Parser
                self.io_handler.write_snapshot(content=html)

                col_data = get_structured_data(html)

                self.io_handler.write_to_csv(
                    page_number=for_page if (page_scoped and for_page is not None) else page,
                    data=col_data,
                )

                time.sleep(2)
                ex.scroll_into_view(scroll_container)

                time.sleep(1)
                clickable_el = ex.find(XPATHS["next_page_btn"])
                ex.click_element(clickable_el)

        except IndexError:
            # IndexError fires when the UI page count diverges from num_of_pages
            log.info(f"Scrape complete: {page - 1} pages processed")
            time.sleep(3)
        finally:
            time.sleep(2)
            ex.quit_session()
