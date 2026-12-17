# Example pages

What the engine prints for one invented example: Claimly, a venture, and two drafts of a pilot agreement from Acme Insurance. Nobody here is real.

These files are written by `python3 tools/build.py` and never by hand, and a test fails when they are stale. The two drafts and the answers that were recorded about them are in `tests/fixtures`.

| File | What it is |
| --- | --- |
| `first-conversation` | The list to bring to a first conversation, before any text exists |
| `card-draft-1` | The card of the customer's first draft |
| `card-draft-2` | The card after one round of negotiation |
| `what-moved` | The clauses that moved between the two drafts |
| `negotiation-list` | The negotiation list of the second draft |
| `lawyer-brief` | The business page for the lawyer |

Each exists in English (`.en.md`) and in Hebrew (`.he.md`).
