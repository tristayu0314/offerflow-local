# Local installation reference

## Supported targets

- macOS
- Windows
- Python 3.10+ for the initial local runtime
- modern browser for the localhost UI

A native wrapper/installer can be added after the runtime reaches feature parity.

## Private data directory

Use `OFFERFLOW_DATA_DIR` when explicitly configured. Otherwise use:

- macOS: `~/Library/Application Support/OfferFlow/`
- Windows: `%LOCALAPPDATA%\\OfferFlow\\`
- Linux development: `~/.local/share/OfferFlow/`

Expected persistent files include `offers.sqlite3` and a local signing secret.

The installation directory must be replaceable without deleting business data.

## Architecture

```
Browser/PWA
    |
 localhost
    |
OfferFlow Local API
    |
 SQLite
```

Optional AI extraction is a side adapter:

```
Offer text -> provider adapter -> candidate fields -> Review -> SQLite
```

It is never a direct write path.

## Offline definition

Offline means normal viewing, editing, tracking, local extraction for supported documents, and deadline checking do not require a network connection.

An external AI provider naturally requires internet for the extraction request. The rest of OfferFlow remains local.

## Packaging sequence

1. Stable local runtime and schema.
2. Feature parity with current OfferFlow business rules.
3. Reminder/notification tests.
4. macOS launcher/package.
5. Windows launcher/package.
6. Native background behavior only if needed.
