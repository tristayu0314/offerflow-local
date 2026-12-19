---
name: offerflow-deploy
description: Install, configure, validate, upgrade, and repair OfferFlow Local. Local-first SQLite storage, offline tracking/reminders, and optional user-supplied AI extraction.
---

# OfferFlow Local Deploy

Use this skill when a user asks to install, configure, run, upgrade, repair, or package OfferFlow Local.

## Product contract

OfferFlow Local is the single-computer edition.

- Persistent student/Offer business data stays on the user's computer.
- SQLite is the source of truth.
- Cloudflare, D1, a domain, Google OAuth, Microsoft OAuth, and VAPID are not required.
- Normal tracking must work without internet after installation.
- AI is optional.
- macOS and Windows are first-class targets.

## Core workflow

Preserve this business flow:

1. Upload an Offer or paste its text.
2. Extract candidate fields locally or with optional AI.
3. Always show Review.
4. Save only reviewed structured fields.
5. Track Accept Offer and Deposit independently.
6. Support multiple offers/programmes for the same student.
7. Allow exactly one Final Choice per student.
8. When a Final Choice exists, other offers for that student with a paid deposit automatically show Refund Needed.
9. Check deadlines when OfferFlow starts.

Never infer that Accepted means Deposit Paid.

## Data boundary

Store the SQLite database and application secrets in the OS user application-data directory, never in the git checkout.

Do not commit:
- SQLite databases or WAL/SHM files;
- uploaded Offers;
- extracted full Offer text;
- API keys;
- PINs/secrets;
- exports containing student data.

Do not retain the original Offer/full pasted text after extraction and Review unless a future explicit retention feature is enabled by the user.

## Optional AI

AI must be OFF by default.

When the user enables AI:
- use credentials supplied by that user;
- keep credentials on that computer and out of git;
- clearly disclose that selected Offer content sent for extraction leaves the computer and goes to the chosen provider;
- use a provider adapter instead of coupling business logic to one vendor;
- return AI extraction to Review;
- never let AI directly set acceptance, deposit-paid, final-choice, refund-needed, or completion state.

The non-AI extraction path must remain usable.

## Reminders

Default reminder offsets: 7, 3, 1 days.

Local v1:
- in-app reminder;
- deadline scan on application startup;
- local desktop notification while the runtime is active and notification permission is granted.

Never invent a date for TBC/unknown deadlines.

Do not claim notifications work while the application is fully closed until a native background component has actually been implemented and tested.

## Install

Read `references/local-install.md`.

Run:

```bash
python3 tools/preflight.py
```

Use an isolated virtual environment. Set `OFFERFLOW_DATA_DIR` to the private OS application-data directory before starting the app.

## Upgrade safety

- Back up SQLite before schema migration.
- Use additive/idempotent migrations.
- Never replace a user's database with a sample database.
- Preserve current records.
- Run automated tests before declaring an upgrade successful.

## Definition of done

Do not call Local v1 complete until tests prove:
- database is outside the repository;
- Upload -> Review -> Track works;
- Accept and Deposit are independent;
- multiple offers per student work;
- Final Choice is unique per student;
- other paid deposits become Refund Needed automatically;
- 7/3/1 deadline scan works;
- AI disabled mode works;
- optional AI cannot bypass Review.
