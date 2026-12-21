# OfferFlow Local

**A privacy-first, open-source Offer management and deadline tracker that runs on your own computer.**

OfferFlow Local is designed for education consultants, advisers, students, and small teams that need to track university Offers without sending their working database to a hosted OfferFlow server.

**Local data · Offline tracking · Optional AI · No Cloudflare required**

> **Development status:** early development. Please use test data for now. The first public release will follow after the Local runtime, migrations, backup path, and core workflow pass automated tests.

## Why Local?

Offer documents can contain personal and application information. OfferFlow Local keeps its persistent business database on the computer running the app.

You do not need a Cloudflare account, D1 database, domain, or OfferFlow cloud account.

## Planned Local v1

- Upload an Offer or paste Offer text
- Review extracted information before saving
- Track **Accept Offer** and **Deposit** independently
- Track multiple offers/programmes for one student
- Mark one offer as **Final Choice**
- Automatically flag **Refund Needed** on other paid deposits
- 7 / 3 / 1 day deadline checks
- In-app reminders and local desktop notifications while OfferFlow is running
- Local SQLite storage
- macOS and Windows support
- Optional AI-assisted extraction

## AI is optional

OfferFlow Local is designed to work with AI **off**.

If you choose to connect an external AI provider, selected Offer content used for extraction is sent to that provider. Extracted fields always return to **Review** before they can be saved.

AI is not allowed to directly change acceptance, deposit, Final Choice, or refund status.

Your API credentials must stay on your own computer and must never be committed to this repository.

## Privacy model

Persistent OfferFlow business data is stored in a local SQLite database outside the application source directory.

The project is designed not to commit or retain private runtime data such as:

- student records;
- SQLite databases;
- uploaded Offer documents;
- API keys and local secrets.

External AI is the explicit exception: content you choose to send for AI extraction leaves your computer and is handled under that provider's terms.

## Project status

Development happens on `develop`. Stable, tested releases will be promoted to `main`.

Current foundation:

- reusable deployment Skill
- architecture/privacy contract
- local environment preflight
- secret/database-safe `.gitignore`

Next milestone: the Local SQLite schema and Offer business rules.

## Run on macOS

For the current development build:

1. Download or clone the `develop` branch.
2. In Finder, open the OfferFlow Local folder.
3. Double-click `start_mac.command`.
4. On first launch, macOS may ask you to allow the script and the launcher installs the Python components into a private `.venv`.
5. OfferFlow opens automatically at `http://127.0.0.1:8765`.

Your working database is stored separately at:

`~/Library/Application Support/OfferFlow/offers.sqlite3`

Updating or replacing the application folder therefore does not replace the working database.

Image/scanned-PDF OCR is optional. If Homebrew is available, install the local OCR engine once with:

```bash
brew install tesseract
```

OfferFlow still starts without Tesseract; only OCR-based uploads are unavailable.

> This is the development one-click launcher, not yet a signed/notarized macOS `.app` or `.dmg`.

## For developers

Run the read-only environment check:

```bash
python3 tools/preflight.py
```

See `docs/ARCHITECTURE.md` for the Local architecture and `skills/offerflow-deploy/` for the reusable deployment Skill.

## License

OfferFlow Local is open source under the **MIT License**.
