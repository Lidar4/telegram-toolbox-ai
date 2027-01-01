# Reusable Open-Source Components

This project should reuse mature components selectively rather than copying a whole unrelated bot repository.

## Evaluated candidates

### 1. aiogram — Telegram Bot API framework
- Upstream: https://github.com/aiogram/aiogram
- Docs: https://aiogram.dev/
- Role: keep as the core Telegram framework. It provides async handlers, routers, middleware, filters and FSM support.
- Integration: already used by this repository.

### 2. telegram-utils-bot — modular utility bot
- Upstream: https://github.com/yshalsager/telegram-utils-bot
- License: MIT (verify the current upstream LICENSE before copying individual files).
- Useful ideas/features: plugin lifecycle, file upload/download, archive utilities, audio/video processing and user plugins.
- Integration policy: inspect and port selected feature modules only after dependency, license, command, and security review. Do not import its shell-execution or arbitrary plugin-install paths into the bot process.

### 3. Plugram — plugin architecture reference
- Upstream: https://github.com/isirin1131/plugram
- Role: reference for modular plugin loading, event bus, per-plugin configuration and service separation.
- Integration policy: use architectural ideas; do not adopt wholesale without compatibility and maintenance review.

### 4. Zuko — sandbox execution reference
- Upstream: https://github.com/ShafayetSadi/zuko
- License: MIT.
- Role: reference for non-root Docker execution, read-only filesystem, disabled network, process/memory/CPU limits and temporary workspaces.
- Integration policy: treat as a prototype/reference, not a production security guarantee. Any executor must receive an independent threat-model review and security tests.

## Architecture decision

- Telegram interface: aiogram.
- Feature modules: our own typed plugin/adapter registry; each plugin declares metadata, supported input/output, dependencies, permissions and resource limits.
- Tool discovery: GitHub Search API, with license, maintenance and platform metadata.
- Tool intake: ZIP validation and static inspection first; no uploaded archive is executed during intake.
- Execution: separate worker service, never inside the Telegram bot process. Containers must be non-root, ephemeral, read-only by default, no host Docker socket, strict CPU/RAM/PID/time/storage limits, and network disabled unless a reviewed allowlist is explicitly needed.
- Approval: admin approval required before installing or enabling a new third-party tool.

## Why not clone one giant Telegram bot?

A general-purpose bot can provide useful feature examples, but its assumptions, dependencies, shell commands, plugin trust model and runtime permissions may not match this project. Selective integration reduces dependency bloat and avoids silently granting third-party plugins access to the bot token or host.

## Current implementation boundary

The current bot supports admin-gated GitHub repository search, Gemini prompts and ZIP structural inspection. It does not yet provide persistent plugin installation or arbitrary tool execution. Those remain later milestones and must be built around isolated workers.
