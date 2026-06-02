# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Discord bot built with [nextcord](https://github.com/nextcord/nextcord) that integrates with [Intelligence X](https://intelx.io/) to let server members search and download files from leaked credential databases.

## Setup & Running

```bash
poetry install
poetry run bot        # runs src.main:main
```

Copy `.env.example` to `.env` and fill in all required values before running.

## Environment Variables

All vars are validated at startup via `src/config.py` (pydantic-settings). The bot exits immediately with a descriptive error if any are missing.

| Variable | Type | Description |
|---|---|---|
| `DISCORD_TOKEN` | str | Bot token |
| `INTELX_FREE_KEY` | str | Free-tier IntelX API key (search/metadata) |
| `INTELX_RESEARCH_KEY` | str | Paid IntelX API key (file download) |
| `INTELX_CHANNEL_ID` | int | Channel where bot commands are accepted |
| `LOG_CHANNEL_ID` | int | Channel where download activity is logged |

## Architecture

### Entry point flow

`src/main.py` creates the `commands.Bot` instance, registers the global `on_application_command_error` handler (which surfaces `CheckFailure` messages as ephemeral replies), then calls `bot.load_extension('src.cogs.intelx')` and `bot.run(settings.discord_token)`.

### Config (`src/config.py`)

Exports a single `settings` singleton of type `Settings(BaseSettings)`. Import it everywhere with `from src.config import settings` (or `from ..config import settings` from within a cog). All `os.environ` access is forbidden — use `settings.*` instead.

### Cog (`src/cogs/intelx.py`)

Single cog `Intelx` with three slash commands:

- **`/download did:<DID>`** — The main command. Restricted to `INTELX_CHANNEL_ID` via `@application_checks.check(in_whitelisted_channel)`. Flow:
  1. Sends a loading message (ephemeral).
  2. Calls `free_key.INTEL_SEARCH(uuid)` + `INTEL_SEARCH_RESULT(...)` to resolve the DID into file metadata (type, bucket, name).
  3. Calls `research_key.FILE_READ(...)` to download the file into a `NamedTemporaryFile`.
  4. Edits the loading message with the file as an ephemeral attachment.
  5. Calls `log_message(...)` to send a log embed + the same file to `LOG_CHANNEL_ID`.

- **`/how_to_obtain_did [mention]`** — Explains how to find a DID on intelx.io. If `mention` is provided, the reply is public and tags the user; otherwise it is ephemeral.

- **`/balance`** — Owner-only stub (defers, no response yet).

### Two IntelX clients

The cog initialises two `IntelXAPI` instances:
- `self.free_key` — points to `https://free.intelx.io`, used for searching (no file download credits consumed).
- `self.research_key` — default endpoint, used for `FILE_READ` (paid, consumes credits).

### Channel guard

`in_whitelisted_channel(interaction)` checks `interaction.channel.id` against `WHITELISTED_CHANNELS` (currently just `settings.intelx_channel_id`). Raises `commands.CheckFailure` on violation; the global error handler in `main.py` sends the error string as an ephemeral reply.

### Adding new cogs

Create `src/cogs/<name>.py` with a `setup(bot)` function and add `bot.load_extension('src.cogs.<name>')` in `main.py`.
