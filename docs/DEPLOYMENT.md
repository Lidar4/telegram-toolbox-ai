# Deployment guide

## Important: GitHub is source control, not a persistent bot host

A Telegram long-polling bot must run continuously on a server/container. GitHub Actions is used here for tests; it is not a suitable always-on host for the bot.

## Required runtime environment

- `TELEGRAM_BOT_TOKEN`: token from BotFather
- `TELEGRAM_ADMIN_IDS`: comma-separated numeric Telegram user IDs (example format: `123456789`; do not copy this example as your own ID)
- `GEMINI_API_KEY`: optional Gemini key for `/ask`

Optional:
- `GITHUB_TOKEN`: optional token for higher GitHub API rate limits
- `MAX_ZIP_MB`: default 40
- `MAX_ZIP_FILES`: default 500
- `MAX_ZIP_UNPACKED_MB`: default 200

## Docker deployment

1. Use a trusted Linux host that supports Docker Compose.
2. Create a private `.env` file from `.env.example` on the host. Never commit it.
3. Set the environment variables listed above.
4. Run `docker compose up -d --build`.
5. Check logs with `docker compose logs -f toolbox-bot`.
6. Send `/start` to the Telegram bot, then `/whoami`. Add your numeric ID to `TELEGRAM_ADMIN_IDS` and restart the service.

The included Compose service has a read-only root filesystem, drops Linux capabilities, disables privilege escalation, and limits CPU/RAM. It is only the Telegram bot runtime, not a sandbox for arbitrary uploaded programs.

## Current command set

- `/start`, `/help`
- `/whoami`
- `/status` (admin only)
- `/search <keywords>` (admin only)
- `/ask <question>` (admin only; requires Gemini key)
- `/inspect` then upload a ZIP (admin only)

## Not implemented yet

Uploaded archives are inspected but not extracted into a persistent tool library and never executed. Installing and running third-party tools requires a separate isolated worker service with strict CPU, memory, process, filesystem, timeout and network controls. Do not enable arbitrary shell execution in the bot container.
