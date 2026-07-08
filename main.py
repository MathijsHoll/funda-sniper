import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from scraper.browser import BlockedError, browser_page
from scraper.config import ConfigError, load_config
from scraper.detail import fetch_detail
from scraper.fetch import fetch_listing_ids
from scraper.filters import matches
from scraper.notify import format_listing_message, send
from scraper.state import is_seen, load_state, mark_seen, save_state


def main() -> int:
    try:
        config = load_config()
    except ConfigError as e:
        print(f"Config error: {e}", file=sys.stderr)
        return 1

    state = load_state(config.state_path)

    try:
        with browser_page() as page:
            listings = fetch_listing_ids(page, config.funda_search_url, already_seen=set(state["seen"]))
            print(f"Found {len(listings)} listings on search page(s)")

            candidates = [l for l in listings if not is_seen(state, l["id"])]
            print(f"{len(candidates)} are new since last run")

            if not state["bootstrapped"]:
                print("First run: bootstrapping seen list without sending notifications")
                for listing in candidates:
                    mark_seen(state, listing["id"])
                state["bootstrapped"] = True
                save_state(config.state_path, state)
                return 0

            matched_count = 0
            for listing in candidates:
                detail = fetch_detail(page, listing)
                if matches(detail):
                    matched_count += 1
                    message = format_listing_message(detail)
                    if config.dry_run:
                        print("[DRY RUN] Would send:\n" + message)
                    else:
                        send(config.telegram_bot_token, config.telegram_chat_id, message)
                mark_seen(state, listing["id"])
                save_state(config.state_path, state)

            print(f"{matched_count} new listing(s) matched filters")

    except BlockedError as e:
        print(f"Blocked by Funda: {e}", file=sys.stderr)
        alert = (
            "⚠️ Funda Sniper scan was blocked by Funda's bot protection. "
            "The scraper may need a different approach (proxy or local run)."
        )
        if config.dry_run:
            print("[DRY RUN] Would send block alert:\n" + alert)
        else:
            try:
                send(config.telegram_bot_token, config.telegram_chat_id, alert)
            except Exception as notify_err:
                print(f"Failed to send block alert: {notify_err}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
