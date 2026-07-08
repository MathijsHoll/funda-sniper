import re

from scraper.browser import BlockedError, accept_cookies, is_blocked

BASE_URL = "https://www.funda.nl"
LISTING_HREF_RE = re.compile(r"^/detail/koop/[^/]+/(huis|appartement)-[^/]+/(\d+)/?$")


def fetch_listing_ids(page, search_url: str, already_seen: set = frozenset(), max_pages: int = 50) -> list[dict]:
    # Results must be sorted newest-first (see README) so that stopping once a page
    # contributes nothing beyond already_seen is safe: everything older is either
    # already recorded or irrelevant, and never resurfaces above unseen new listings.
    listings = {}
    for page_num in range(1, max_pages + 1):
        url = search_url if page_num == 1 else _with_page_param(search_url, page_num)
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1500)
        accept_cookies(page)
        page.wait_for_timeout(1000)

        html = page.content()
        if is_blocked(html):
            raise BlockedError(
                "Funda served a bot-verification page instead of search results"
            )

        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")

        found_new_this_page = 0
        for href in hrefs:
            if not href:
                continue
            m = LISTING_HREF_RE.match(href)
            if not m:
                continue
            property_type, listing_id = m.group(1), m.group(2)
            if listing_id in listings:
                continue
            listings[listing_id] = {
                "id": listing_id,
                "url": BASE_URL + href,
                "property_type": property_type,
            }
            if listing_id not in already_seen:
                found_new_this_page += 1

        if found_new_this_page == 0:
            break

    return list(listings.values())


def _with_page_param(url: str, page_num: int) -> str:
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}search_result={page_num}"
