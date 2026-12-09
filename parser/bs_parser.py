import logging

from bs4 import BeautifulSoup
from bs4.element import Tag
from selenium.common.exceptions import NoSuchElementException

from utils import ColumnData, DataList, StrOrNull

log = logging.getLogger(__name__)

_SELECTORS = {
    "result_card": "_lvm1d7",
    "type": "_1idnaau",
    "title": "_lvwrwt",
    "rating": "_y10azs",
    # Businesses with branches wrap the address with a "N branches" link
    "address_outer": "_14quei",
    "address_inner": "_sfdp8cg",
    # Single-location businesses render the address in one span
    "address_single": "_3yxk2u",
}


def extract_address_val(card: Tag) -> StrOrNull:
    # First inner span is the address; the second is the "N branches" link
    address_tag = card.select_one(
        f"span.{_SELECTORS['address_outer']} > span.{_SELECTORS['address_inner']}"
    ) or card.find("span", class_=_SELECTORS["address_single"])

    if address_tag is None:
        return "null"

    # 2GIS prefixes addresses with a zero-width space and uses non-breaking spaces
    return address_tag.get_text(strip=True).replace("​", "").replace("\xa0", " ")


def get_structured_data(
    html_content: str,
) -> ColumnData:
    doc = BeautifulSoup(html_content, features="html.parser")
    parent_div_results = doc.find_all("div", class_=_SELECTORS["result_card"])

    log.debug(f"{len(parent_div_results)} result cards found")

    titles: DataList = []
    types: DataList = []
    addresses: DataList = []
    ratings: DataList = []

    for res_div in parent_div_results:
        type_tag: Tag | None = res_div.find("div", class_=_SELECTORS["type"])
        title_tag: Tag | None = res_div.find("span", class_=_SELECTORS["title"])
        rating_tag: Tag | None = res_div.find("div", class_=_SELECTORS["rating"])
        address = extract_address_val(res_div)

        if (type_tag or title_tag or rating_tag) is None:
            raise NoSuchElementException("Content Tag(s) are None. Try changing the class_")

        type: StrOrNull = type_tag.text.strip() if type_tag is not None else "null"
        title: StrOrNull = title_tag.text.strip() if title_tag is not None else type
        rating: StrOrNull = rating_tag.text.strip() if rating_tag is not None else "null"

        titles.append(title)
        types.append(type)
        addresses.append(address)
        ratings.append(rating)

    return ColumnData(titles, types, addresses, ratings)
