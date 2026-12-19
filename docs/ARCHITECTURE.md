# OfferFlow Local architecture

## Purpose

OfferFlow Local is intentionally separate from OfferFlow Team/Cloudflare. It is for a user or small office that wants the Offer workflow on a computer without operating a server.

## Product invariants

- Local SQLite is the source of truth.
- Accept Offer and Deposit are separate states.
- A student may have multiple offers.
- One offer may be Final Choice.
- Other offers with paid deposits then become Refund Needed.
- Unknown/TBC deadlines stay unknown.
- AI is an optional extraction helper, not an autonomous workflow actor.

## Privacy model

Persistent business data remains local. External AI is an explicit exception only for the content the user chooses to send for extraction. This distinction must appear in settings/onboarding.

## Planned modules

- `offerflow/db.py`: SQLite connection and migrations
- `offerflow/offers.py`: Offer business rules
- `offerflow/extraction/`: deterministic and optional AI adapters
- `offerflow/reminders.py`: 7/3/1 deadline calculations
- `offerflow/web.py`: localhost application API/UI
- `tests/`: business-rule tests

The first implementation milestone is the data/business layer, not native packaging.
