import re

from scraper.browser import BlockedError, accept_cookies, is_blocked

PRICE_RE = re.compile(r"Vraagprijs[^\d€]{0,10}€\s*([\d.,]+)", re.IGNORECASE)
PRICE_FALLBACK_RE = re.compile(r"€\s*([\d]{2,3}(?:\.\d{3})+)")
# Anchored to the structured "Gebruiksoppervlakten / Wonen" kenmerken field, not free-text
# description, which often states an approximate area ("ruim 100m²") instead of the exact one.
AREA_RE = re.compile(r"Gebruiksoppervlakten[\s\S]{0,20}?Wonen[\s\S]{0,10}?(\d+)\s*m²", re.IGNORECASE)
# Bedroom count only appears in the structured "Aantal kamers: 6 kamers (3 slaapkamers)" field.
BEDROOMS_RE = re.compile(r"\((\d+)\s*slaapkamers?\)", re.IGNORECASE)
GARDEN_RE = re.compile(r"\btuin\b", re.IGNORECASE)


def fetch_detail(page, listing: dict) -> dict:
    page.goto(listing["url"], wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(1000)
    accept_cookies(page)
    page.wait_for_timeout(1000)
    html = page.content()

    if is_blocked(html):
        raise BlockedError(f"Funda blocked detail fetch for {listing['url']}")

    text = page.inner_text("body")
    title = page.title()

    return {
        **listing,
        "address": title.split(" - Funda")[0].strip(),
        "price": _parse_price(text),
        "living_area_m2": _first_int(AREA_RE, text),
        "bedrooms": _first_int(BEDROOMS_RE, text),
        "has_garden": bool(GARDEN_RE.search(text)),
    }


def _first_int(pattern: re.Pattern, text: str):
    m = pattern.search(text)
    return int(m.group(1)) if m else None


def _parse_price(text: str):
    m = PRICE_RE.search(text) or PRICE_FALLBACK_RE.search(text)
    if not m:
        return None
    digits = re.sub(r"[^\d]", "", m.group(1))
    return int(digits) if digits else None
