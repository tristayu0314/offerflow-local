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

## Local OCR

JPG/JPEG/PNG and scanned PDFs can be read with optional local OCR. OCR runs on the same computer; OfferFlow does not upload the image for OCR.

Install the Tesseract engine:

### macOS

```bash
brew install tesseract
```

### Windows

Install a current Tesseract for Windows and ensure `tesseract.exe` is available on `PATH`.

For scanned-PDF OCR, install OfferFlow with the PDF OCR extra:

```bash
python -m pip install -e ".[ocr-pdf]"
```

Image OCR works with the standard OfferFlow Python installation once the Tesseract engine is installed.

English (`eng`) is the default OCR language for Offer documents. Additional Tesseract language packs can be installed locally later without changing OfferFlow's privacy model.
