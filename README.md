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

## For developers

Run the read-only environment check:

```bash
python3 tools/preflight.py
```

See `docs/ARCHITECTURE.md` for the Local architecture and `skills/offerflow-deploy/` for the reusable deployment Skill.

## License

OfferFlow Local is open source under the **MIT License**.
