import os


class ConfigError(Exception):
    pass


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"Missing required environment variable: {name}")
    return value


class Config:
    def __init__(self):
        self.funda_search_url = _required("FUNDA_SEARCH_URL")
        self.telegram_bot_token = _required("TELEGRAM_BOT_TOKEN")
        self.telegram_chat_id = _required("TELEGRAM_CHAT_ID")
        self.dry_run = os.environ.get("DRY_RUN", "").strip() == "1"
        self.state_path = os.environ.get("STATE_PATH", "seen_ids.json")


def load_config() -> Config:
    return Config()
