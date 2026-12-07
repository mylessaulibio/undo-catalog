# Contributing

Thanks for helping. Every row in this catalog points at a vendor's own docs. A row with no source is not accepted.

## Add a row

1. Find the vendor's official docs page for the action (the API reference page, or the product docs page that describes the action).
2. Read it. Decide the label using the definitions in [docs/schema.md](docs/schema.md). Only label what the page supports. If it is unclear, use `UNKNOWN` and say in `notes` what the page leaves out.
3. Add one line to `data/actions.csv`. Fill every required field. Copy one short sentence from the page into `evidence`. If the endpoint path is printed on a different official page than the one that supports the label, put that page in `endpoint_source_url`.
4. Run `python3 scripts/csv_to_json.py`, then `python3 scripts/validate.py`.
5. Open a pull request. In the description, paste the source URL and the date you read the page.

## What a pull request must include

- The official docs URL for every row it adds or changes.
- A source that supports the label. A blog post, a forum answer or a memory of how it works is not a source.
- `checked_date` set to the day you read the page.
- A note when the docs cover only the vendor's app and not the API.

## Changing or removing a row

If a vendor changed its docs, update the row, change `checked_date`, and cite the new page. If a page no longer exists, open an issue or a pull request and mark the row `UNKNOWN` until a new source is found.

## Style

- Plain words. No marketing language.
- Do not write that this catalog, or any tool, verifies, enforces or guarantees anything.
- Mark inference as inference in `notes`.
- Do not add real customer data, keys, tokens or account IDs anywhere.

## What the check script does and does not do

`scripts/validate.py` checks the shape of the file. It does not read your source page. A reviewer will.
