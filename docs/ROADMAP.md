# Roadmap

## Phase 1 — Foundation (current)
- [x] Admin-gated Telegram polling bot
- [x] Public GitHub repository search
- [x] ZIP structural inspection with size, file-count and path-traversal checks
- [x] Basic Docker hardening and CI tests
- [ ] Configure deployment secrets and admin Telegram ID
- [ ] Run CI and verify a live Telegram `/start`

## Phase 2 — Tool catalogue
- [ ] Persist approved tool metadata
- [ ] Tool detail pages and license/maintenance checks
- [ ] GitHub release/source download workflow

## Phase 3 — Safe installation
- [ ] Static dependency manifest parsing
- [ ] Allowlisted package installation
- [ ] Isolated worker containers with no host mounts, no privileged mode, CPU/RAM/PID/time limits
- [ ] Network disabled by default; explicit per-tool allowlist

## Phase 4 — Tool execution
- [ ] Typed tool adapters (not arbitrary shell commands)
- [ ] Per-user job queue and cancellation
- [ ] Output size/time limits and audit logs

## Phase 5 — AI-assisted discovery
- [ ] Gemini-based repository ranking and explanations
- [ ] Human approval before installing or executing a new tool

## Safety non-goals
- Never execute uploaded ZIP contents inside the Telegram bot container.
- Never run untrusted install scripts on the host.
- Never expose secrets in Telegram messages or logs.
