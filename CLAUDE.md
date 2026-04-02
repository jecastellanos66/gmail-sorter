# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

Requires a `credentials.json` from Google Cloud Console with the Gmail API enabled. On first run, an OAuth browser flow generates `token.json` (cached for subsequent runs).

Install dependencies:
```
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

## Running

```
python gmail_sorter.py
```

## Architecture

`gmail_sorter.py` is a single-file script with a rule-based Gmail labeler:

- **Authentication** — OAuth2 via `credentials.json`/`token.json` using the `gmail.modify` scope.
- **Rule engine** — `sort_emails()` takes a list of `{query, label}` rules. Each rule runs a Gmail search query and applies the named label to all matching messages.
- **Label management** — `get_or_create_label()` looks up existing labels before creating new ones to avoid duplicates.
- **Entry point** — `main()` defines the rules and calls `sort_emails()`.

To add new sorting rules, extend the `rules` list in `main()` with Gmail search query syntax.
