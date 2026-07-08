import json
import os


def load_state(path: str) -> dict:
    if not os.path.exists(path):
        return {"seen": [], "bootstrapped": False}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("seen", [])
    data.setdefault("bootstrapped", False)
    return data


def save_state(path: str, state: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
        f.write("\n")


def is_seen(state: dict, listing_id: str) -> bool:
    return listing_id in state["seen"]


def mark_seen(state: dict, listing_id: str) -> None:
    if listing_id not in state["seen"]:
        state["seen"].append(listing_id)
