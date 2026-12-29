# undo-catalog

[![validate](https://github.com/mylessaulibio/undo-catalog/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/mylessaulibio/undo-catalog/actions/workflows/validate.yml)

**A sourced field guide to which AI agent actions can be undone, and how, with a vendor docs link on every row.**

Tested on Windows, macOS and Linux. [See the test runs](https://github.com/mylessaulibio/undo-catalog/actions/workflows/validate.yml).

When an agent sends an email, issues a refund or deletes a bucket, can anyone take it back? This repo keeps one row per action, with a label, the undo window if the docs give one, the exact step that undoes it, and the vendor's own docs page that supports the label. Where the docs don't say, the row says UNKNOWN and explains why.

> Read [DISCLAIMER.md](DISCLAIMER.md) before you rely on any row. The catalog is a starting point. Each row was checked on a date, and vendors change behavior.

## Try it in 60 seconds

```bash
git clone https://github.com/mylessaulibio/undo-catalog.git
cd undo-catalog
python3 scripts/validate.py
python3 undo_catalog.py stripe refund
python3 undo_catalog.py gmail trash
```

Python 3 only, nothing to install. The `validate.py` command checks the shape of the data file and prints the row counts. The other two look up an action, print its label and the vendor docs link, and show the MCP `destructiveHint` this catalog suggests.

Use it from your own code:

```python
from undo_catalog import lookup, destructive_hint

row = lookup("gmail", "trash")[0]
print(row["label"], row["compensating_action"], destructive_hint(row["label"]))
```

Or open [data/actions.csv](data/actions.csv) or [data/actions.json](data/actions.json) directly. They hold the same rows.

## What is in it

51 rows across 15 services, each checked on 2026-12-07: Gmail API, Stripe, Slack, GitHub, AWS S3, AWS EC2, AWS SES, PostgreSQL, Google Calendar API, Microsoft Graph, Twilio, SendGrid, Google Drive API, Notion API, Cloudflare API.

| Label | Rows |
| --- | --- |
| reversible | 16 |
| compensable | 11 |
| irreversible | 15 |
| UNKNOWN | 9 |

Nine rows say UNKNOWN. That's on purpose. For actions like sending an email through an API, the cited docs describe the send and say nothing about recalling it, so the row says so and doesn't guess.

## What the labels mean

- **reversible**: the docs describe a way to put things back, and the row names the exact step. Example: trash a Drive file, then restore it within 30 days.
- **compensable**: no exact restore, but the docs describe a separate action that offsets it. Example: a successful Stripe payment can be refunded.
- **irreversible**: the docs say it is permanent or can't be undone. Example: Gmail's `messages.delete`.
- **UNKNOWN**: the cited docs don't say. The row's notes say what is missing. It does not mean safe, and it does not mean unsafe.

The full rules are in [docs/schema.md](docs/schema.md).

## How it ties to the third Stop Test number

The Stop Test counts three things after a stop order: seconds to the last action, actions after the stop, and how many of those actions cannot be undone. This catalog is where you look up that third one. When your agent calls `DELETE /v1/customers/{id}` after the stop, the row for it says whether the vendor's docs call that permanent.

The catalog doesn't run a test, stop an agent or count anything for you. It gives you sourced labels to start from. The notional runs in [stop-test-harness](https://github.com/mylessaulibio/stop-test-harness) carry their own per-action `reversible` flag, and these rows are a reference you can use when you set those flags.

## Using it with MCP

MCP tools can carry a `destructiveHint` boolean. In the MCP schema (2026-07-28), true means the tool "may perform destructive updates to its environment" and false means the tool "performs only additive updates". The schema defaults are `readOnlyHint` false, `destructiveHint` true, `idempotentHint` false and `openWorldHint` true. It has no reversible or compensable field, and the MCP spec says clients "MUST consider tool annotations to be untrusted unless they come from trusted servers".

`undo_catalog.destructive_hint(label)` is a small convention of this catalog, not part of MCP: `irreversible`, `compensable` and `UNKNOWN` map to `True`, and `reversible` maps to `False`. `UNKNOWN` maps to `True` because MCP's own default is true. If you want to treat every deletion as destructive, pass `reversible_is_destructive=True`. Read the label and the notes, not just the hint.

## Add a row

Every row needs an official vendor docs URL that supports the label. See [CONTRIBUTING.md](CONTRIBUTING.md). A pull request must cite the docs.

`scripts/validate.py` runs in CI on every push to `main` and every pull request. It checks that rows have a source URL, labels are valid, and there are no duplicates. It checks the shape of the file only. It does not read the source pages, so a person still has to.

Last tested on Dec 22, 2026: Ubuntu 26.04 Linux with Python 3.10.22 and 3.13.18, macOS 26.7.3 (arm64) with Python 3.10.11 and 3.13.17, and Windows Server 2025 with Python 3.10.11 and 3.13.17. On each, `scripts/validate.py` passed (51 rows, 15 services), rebuilding `data/actions.json` from `data/actions.csv` gave no difference, and the `undo_catalog.py` lookups for `stripe refund` and `gmail trash` ran. This checks the shape of the data only. It does not read the vendor docs pages. These checks are scheduled to run on Linux and Windows every Monday, and on Linux, macOS and Windows when the code changes. See the [workflow runs](https://github.com/mylessaulibio/undo-catalog/actions/workflows/validate.yml).

## Related repos and a self-check

- [stop-authority](https://github.com/mylessaulibio/stop-authority): post-stop audit, fail-closed guard, and blast radius scan for AI agents.
- [stop-test-harness](https://github.com/mylessaulibio/stop-test-harness): a starter harness for a timed sandbox Stop Test. Run notional agents, issue a stop, and count what happens after.
- [agent-incident-ledger](https://github.com/mylessaulibio/agent-incident-ledger): a public ledger of real AI agent failures, scored on three stop numbers.

Not sure how your own agent would do? Take the free Brake Drill self-check. Ten questions, no pitch: https://killswitch.aihabits.ai/?utm_source=github&utm_medium=repo&utm_campaign=undo-catalog

## Want this running in-house?

When someone presses stop, what does your agent still do? We find out together in two weeks, on one agent, in your staging copy.

Your team stays at the keyboard. I never touch your systems, data or keys.

**Ready to start:** one agent picked, one person who can press stop, a backup, and a staging copy.

**Complete when:** your team has timed the stop, listed what still happened after it, and watched the check refuse an action. Every open gap has an owner and a date.

Start with a [free 15-minute call](https://calendly.com/myles-aihabits/score-read-back?utm_source=github&utm_medium=repo&utm_campaign=undo-catalog).

## License

MIT. See [LICENSE](LICENSE).
