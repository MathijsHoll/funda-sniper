MAX_PRICE = 360_000
MIN_LIVING_AREA_M2 = 55
MIN_BEDROOMS = 2
REQUIRE_GARDEN = True
ALLOWED_PROPERTY_TYPES = {"huis", "appartement"}


def matches(listing: dict) -> bool:
    price = listing.get("price")
    living_area = listing.get("living_area_m2")
    bedrooms = listing.get("bedrooms")
    has_garden = listing.get("has_garden")
    property_type = listing.get("property_type")

    if price is None or price > MAX_PRICE:
        return False
    if living_area is None or living_area < MIN_LIVING_AREA_M2:
        return False
    if bedrooms is None or bedrooms < MIN_BEDROOMS:
        return False
    if REQUIRE_GARDEN and not has_garden:
        return False
    if property_type not in ALLOWED_PROPERTY_TYPES:
        return False
    return True
