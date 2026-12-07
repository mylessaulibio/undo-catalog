# Schema

One row per action. The data lives in `data/actions.csv`. `data/actions.json` is the same data in JSON, rewritten from the CSV by `scripts/csv_to_json.py`.

## Fields

| Field | Required | What goes in it |
| --- | --- | --- |
| `id` | yes | Unique. Lowercase letters, digits, dots and dashes. Pattern: `service.short-action`. |
| `service` | yes | The vendor or product, such as `Stripe` or `Gmail API`. |
| `action` | yes | What the agent does, in plain words. If the answer depends on a setting (for example S3 versioning), write one row per case and say the case in the action. |
| `api_endpoint_or_method` | yes | The endpoint, method or statement. Copy it from the cited page. Say so if the page documents a web screen instead of an API. If the path is printed on a different page than the one that supports the label, put that page in `endpoint_source_url`. |
| `label` | yes | `reversible`, `compensable`, `irreversible` or `UNKNOWN`. See below. |
| `undo_window` | no | How long the undo is available, in the docs' words. Write "No limit stated on the cited page" when the docs give none. Leave empty for `irreversible` and `UNKNOWN`. |
| `compensating_action` | yes for `reversible` and `compensable` | The exact call or step that undoes or offsets the action. |
| `notes` | yes for `UNKNOWN` | Caveats. If a note is an inference and not from the docs, the note says "inference". For `UNKNOWN`, say what the docs leave unclear. |
| `source_url` | yes | One official vendor docs URL that supports the label. HTTPS only. |
| `endpoint_source_url` | no | Official docs URL that prints `api_endpoint_or_method`, when that path is not on `source_url`. HTTPS only. Leave empty when the endpoint is printed on `source_url`. |
| `extra_source_urls` | no | More official URLs, separated by spaces, that support the window or the compensating action. |
| `evidence` | yes | A short sentence copied from `source_url` that supports the label. A reviewer should be able to find it on the page. |
| `checked_date` | yes | The date someone read the page, as `YYYY-MM-DD`. |

## Labels

The label describes what the cited docs support, not what is likely true.

- **reversible**: the docs describe a way to put things back the way they were, by the same vendor, with the exact step named in `compensating_action`. Example: move a Drive file to the trash, then restore it.
- **compensable**: the docs describe no exact restore, but they describe a separate action that offsets the effect. Example: a successful Stripe payment can be refunded. The offset does not erase what happened. A refund leaves a charge and a refund on the record.
- **irreversible**: the docs say the action is permanent or cannot be undone, or they say a state cannot be left (for example, a canceled Stripe subscription can't be restarted). Re-creating something by hand can still be possible. When the docs mention that, it goes in `compensating_action` or `notes`, and the label stays `irreversible` because the original object is gone.
- **UNKNOWN**: the cited docs do not say either way. `notes` must say what is missing. `UNKNOWN` is a finding, not a gap to hide. It is not the same as `irreversible`.

## Rules of thumb

- Do not label from memory or from a blog post. Only the vendor's own docs count.
- Do not treat a feature in a vendor's app (such as Gmail's Undo Send button) as proof that the API behaves the same way. If the docs only cover the app, write that in `notes`.
- If an undo works only in some states, put the states in `undo_window` or `notes`.
- Vendors change behavior. `checked_date` says when the page was read.

## What `scripts/validate.py` checks

It checks the shape of the data: columns, required fields, valid labels, HTTPS source URLs (including `endpoint_source_url` when present), a compensating action on `reversible` and `compensable` rows, a note on `UNKNOWN` rows, no duplicate ids or duplicate service, action and endpoint, and that the JSON matches the CSV. It does not read the source pages. A person has to do that.
