# Telegram Toolbox AI

A secure Telegram-based open-source tool discovery and management platform.

## Status

Foundation scaffold is being built. The first release focuses on a Telegram bot, GitHub repository search, and safe ZIP inspection. Uploaded code is **not executed** by the bot. Running third-party tools will require isolated sandbox workers and explicit safety controls.

## Planned capabilities

- Telegram admin-only control interface
- Search public GitHub repositories
- Inspect uploaded ZIP archives safely
- Tool catalogue and metadata
- Optional Gemini-powered tool discovery
- Later: isolated execution workers with CPU, memory, time, network, and filesystem limits

## Security

Never commit bot tokens, API keys, or `.env` files. Configure secrets in GitHub Actions or the deployment platform. Do not run untrusted ZIP contents directly on the bot host.
