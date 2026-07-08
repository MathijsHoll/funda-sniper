import requests

TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"


def send(bot_token: str, chat_id: str, text: str) -> None:
    url = TELEGRAM_API.format(token=bot_token)
    resp = requests.post(
        url,
        data={
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
        },
        timeout=15,
    )
    resp.raise_for_status()


def format_listing_message(listing: dict) -> str:
    price = listing.get("price")
    price_str = f"€ {price:,}".replace(",", ".") if price is not None else "unknown"
    return (
        "🏠 <b>New match!</b>\n"
        f"{listing.get('address', 'Unknown address')}\n"
        f"Price: {price_str}\n"
        f"Living area: {listing.get('living_area_m2')} m²\n"
        f"Bedrooms: {listing.get('bedrooms')}\n"
        f"{listing['url']}"
    )
