# OfferFlow Local

Privacy-first local Offer management and deadline tracking. Student data stays on your computer, with SQLite, offline reminders, and optional AI extraction.

> **Status:** early development. Use synthetic/test data until the Local runtime and migration/backup path have passed the acceptance tests.

## What this edition is

OfferFlow Local is the single-computer edition of OfferFlow. It does not require Cloudflare, D1, a domain, or a server account.

Planned Local v1:

- local SQLite storage in the operating system's private application-data directory;
- Upload -> Review -> Track;
- independent Accept Offer and Deposit tracking;
- multiple offers/programmes per student;
- Final Choice and automatic Refund Needed for other paid deposits;
- startup deadline scan with 7 / 3 / 1 day reminders;
- in-app and local desktop notifications while the runtime is active;
- optional AI extraction using credentials supplied by the user;
- macOS and Windows support.

## AI and privacy

AI is **off by default** and OfferFlow must remain usable without it.

If a user enables an external AI provider, only the Offer content selected for AI extraction is sent to that provider. The resulting fields always return to **Review** before they can be saved. AI never directly changes acceptance, deposit-paid, final-choice, or refund state.

Persistent OfferFlow business data remains in the local SQLite database.

## Repository structure

- `skills/offerflow-deploy/` — reusable install/configure/upgrade Skill
- `docs/ARCHITECTURE.md` — Local architecture and product invariants
- `tools/preflight.py` — read-only environment check

The application runtime will be added incrementally on the `develop` branch and promoted to `main` only after tests pass.

## Development

Run the read-only preflight:

```bash
python3 tools/preflight.py
```

No Cloudflare account or AI account is required.
