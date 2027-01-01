from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _csv_ints(value: str) -> frozenset[int]:
    result: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if part:
            try:
                result.add(int(part))
            except ValueError as exc:
                raise ValueError("TELEGRAM_ADMIN_IDS must be comma-separated numeric Telegram user IDs") from exc
    return frozenset(result)


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_ids: frozenset[int] = _csv_ints(os.getenv("TELEGRAM_ADMIN_IDS", ""))
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    github_token: str = os.getenv("GITHUB_TOKEN", "").strip()
    max_zip_mb: int = int(os.getenv("MAX_ZIP_MB", "40"))
    max_zip_files: int = int(os.getenv("MAX_ZIP_FILES", "500"))
    max_zip_unpacked_mb: int = int(os.getenv("MAX_ZIP_UNPACKED_MB", "200"))


settings = Settings()
