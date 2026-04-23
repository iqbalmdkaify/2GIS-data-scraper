import logging
import time

from executor import XPATHS, ExecutorProtocol
from executor.executor import NoSuchElement
from io_handler import IOHandlerProtocol
from parser.bs_parser import get_structured_data
from utils import build_search_query


class Runner:
    def __init__(
        self,
        executor: ExecutorProtocol,
        io_handler: IOHandlerProtocol,
    ) -> None:
        self.executor = executor
        self.io_handler = io_handler

    def run(self, city: str, query: str, pages: int | None = None) -> None:
        search_url = build_search_query(city_name=city, query=query)

        ex = self.executor
        ex.create_session()
        ex.navigate(url=search_url)

        # 40s gives slow connections enough time; lower if your network is fast
        ex.wait(time=40)

        if pages is None:
            page_count_element = ex.find(XPATHS["result_count"])
            num_of_pages = (int(page_count_element.text) // 12) + 3
        else:
            num_of_pages = pages + 1

        logging.info(f"TOTAL PAGES TO SCRAPE: {num_of_pages - 1}")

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
                html = ex.page_source

                # Snapshot saved for debugging only — not used by the parser
                self.io_handler.write_to_file(content=html)

                col_data = get_structured_data(html)
                self.io_handler.write_to_csv(page_number=page, data=col_data)

                time.sleep(2)
                ex.scroll_into_view(scroll_container)

                time.sleep(1)
                clickable_el = ex.find(XPATHS["next_page_btn"])
                ex.click_element(clickable_el)

        except IndexError:
            # IndexError fires when the UI page count diverges from num_of_pages
            logging.info(f"SCRAPE COMPLETE — {page - 1} PAGES PROCESSED")
            time.sleep(3)
        finally:
            time.sleep(2)
            ex.quit_session()
