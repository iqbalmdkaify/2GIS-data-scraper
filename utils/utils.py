def build_search_query(city_name: str, query: str) -> str:
    search_query_string: str = f"https://2gis.ru/{city_name.lower()}/search/{query.title()}?m"

    return search_query_string
