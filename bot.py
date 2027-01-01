from __future__ import annotations

import asyncio
import html
import logging
import tempfile
from pathlib import Path

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from toolbox.config import settings
from toolbox.github_search import search_repositories
from toolbox.gemini import ask_gemini
from toolbox.zip_inspector import inspect_zip, ZipInspectionError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("toolbox-ai")
dp = Dispatcher()


def is_admin(message: Message) -> bool:
    return bool(message.from_user and message.from_user.id in settings.admin_ids)


async def deny_unconfigured(message: Message) -> None:
    await message.answer("Admin access is not configured yet. Send /whoami to get your Telegram numeric ID, then add it to TELEGRAM_ADMIN_IDS in your deployment secrets.")


@dp.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(
        "🧰 <b>TOOLBOX AI</b>\nOpen-source tool discovery and safe ZIP inspection.\n\n"
        "Commands:\n/search python image processing — find GitHub projects\n"
        "/ask suggest open-source tools for audio cleanup — ask Gemini\n"
        "/inspect — then upload a ZIP to inspect it\n/status — bot configuration status\n/whoami — show your Telegram numeric ID\n/help — help\n\n"
        "⚠️ Uploaded code is inspected only; it is not executed.",
        parse_mode="HTML",
    )


@dp.message(Command("whoami"))
async def whoami(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else "unknown"
    await message.answer(f"Your Telegram numeric ID: <code>{user_id}</code>\nAdd this number to TELEGRAM_ADMIN_IDS in deployment secrets.", parse_mode="HTML")


@dp.message(Command("help"))
async def help_command(message: Message) -> None:
    await start(message)


@dp.message(Command("status"))
async def status(message: Message) -> None:
    if not is_admin(message):
        await deny_unconfigured(message)
        return
    await message.answer(
        "🟢 Bot process is responding\n"
        f"Gemini: {'configured' if settings.gemini_api_key else 'not configured'}\n"
        f"GitHub token: {'configured' if settings.github_token else 'not configured (public search still works)'}\n"
        f"Admin IDs configured: {len(settings.admin_ids)}\n"
        "ZIP execution: disabled by design"
    )


@dp.message(Command("ask"))
async def ask(message: Message) -> None:
    if not is_admin(message):
        await deny_unconfigured(message)
        return
    prompt = (message.text or "").partition(" ")[2].strip()
    if not prompt:
        await message.answer("Usage: /ask suggest open-source tools for audio cleanup")
        return
    await message.answer("🤖 Asking Gemini...")
    try:
        answer = await ask_gemini(prompt)
    except RuntimeError as exc:
        await message.answer(str(exc))
        return
    except httpx.HTTPError as exc:
        log.warning("Gemini request failed (%s)", type(exc).__name__)
        await message.answer("Gemini request failed. Check API quota, key configuration and model availability.")
        return
    # Telegram messages are limited; split long responses into safe plain-text chunks.
    for offset in range(0, len(answer), 3800):
        await message.answer(answer[offset:offset + 3800])


@dp.message(Command("search"))
async def search(message: Message) -> None:
    if not is_admin(message):
        await deny_unconfigured(message)
        return
    query = (message.text or "").partition(" ")[2].strip()
    if not query:
        await message.answer("Usage: /search python image processing")
        return
    await message.answer("🔎 Searching public GitHub repositories...")
    try:
        results = await search_repositories(query)
    except httpx.HTTPError as exc:
        log.warning("GitHub search failed (%s)", type(exc).__name__)
        await message.answer("GitHub search failed. Please try again later.")
        return
    if not results:
        await message.answer("No repositories found. Try different keywords.")
        return
    lines = ["<b>GitHub results</b>"]
    for i, item in enumerate(results, 1):
        url = html.escape(item["url"], quote=True)
        name = html.escape(item["name"])
        language = html.escape(item["language"])
        license_name = html.escape(item["license"])
        description = html.escape(item["description"][:240])
        lines.append(f"\n{i}. <a href=\"{url}\">{name}</a> ⭐ {item['stars']}\n"
                     f"Language: {language} | License: {license_name}\n{description}")
    await message.answer("\n".join(lines), parse_mode="HTML", disable_web_page_preview=True)


@dp.message(Command("inspect"))
async def inspect_help(message: Message) -> None:
    if not is_admin(message):
        await deny_unconfigured(message)
        return
    await message.answer("Upload a ZIP archive in your next message. I will validate its structure and report entry points and warnings. I will not run its code.")


@dp.message(F.document)
async def inspect_document(message: Message, bot: Bot) -> None:
    if not is_admin(message):
        await deny_unconfigured(message)
        return
    document = message.document
    if not document or not document.file_name or not document.file_name.lower().endswith(".zip"):
        await message.answer("Please upload a .zip archive.")
        return
    if document.file_size and document.file_size > settings.max_zip_mb * 1024 * 1024:
        await message.answer(f"File is too large. Limit: {settings.max_zip_mb} MB.")
        return
    try:
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "upload.zip"
            await bot.download(document, destination=destination)
            report = inspect_zip(destination.read_bytes(), max_zip_mb=settings.max_zip_mb,
                                 max_files=settings.max_zip_files, max_unpacked_mb=settings.max_zip_unpacked_mb)
    except ZipInspectionError as exc:
        await message.answer(f"❌ ZIP rejected: {exc}")
        return
    except Exception:
        log.exception("ZIP inspection failed")
        await message.answer("ZIP inspection failed. No files were executed.")
        return
    warnings = report["warnings"] or ["No obvious executable/native binary entries detected. This is not a malware verdict."]
    await message.answer(
        "<b>ZIP inspection report</b>\n"
        f"Files: {report['file_count']}\nUnpacked size: {report['unpacked_bytes'] // (1024 * 1024)} MB\n"
        f"Top-level entries: {html.escape(', '.join(report['top_level']) or 'none')}\n"
        f"Entry hints: {html.escape(', '.join(report['entry_hints']) or 'none')}\n\n"
        "Warnings:\n" + "\n".join(f"• {html.escape(w)}" for w in warnings[:10]) +
        "\n\nExecution: <b>disabled</b>. Inspection does not prove a ZIP is safe.",
        parse_mode="HTML",
    )


async def main() -> None:
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing")
    if not settings.admin_ids:
        log.warning("TELEGRAM_ADMIN_IDS is empty. Bot will only provide /start and /whoami; admin actions are locked.")
    bot = Bot(token=settings.telegram_bot_token)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
