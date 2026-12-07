# REVIEW-NOTES (for the fact-checker)

Status: local draft, two commits, nothing pushed, no GitHub repo, no PyPI. Date of all page reads: 2026-12-07 (America/New_York).

This file was updated after the 2026-12-07 fact-check (`/workspace/content/research/undo-catalog-factcheck-2026-12-07.md`) and the CoS voice check were applied.

How the pages were re-checked after the edits: every `source_url` was fetched with curl on 2026-12-07. All returned HTTP 200. Each row's `evidence` quote was then matched against the fetched page (raw HTML and visible text, with typographic apostrophes, HTML entities, tags, comments and `<wbr>` folded). All 51 matched.

## Counts after the fact-check edits

Confirmed by `python3 scripts/validate.py`:

- 51 data rows, 15 services (was 50; DROP TABLE was split into two rows)
- Labels: reversible 16, compensable 11, irreversible 15, UNKNOWN 9
- Every row has a `source_url`, an evidence quote, and `checked_date` 2026-12-07
- `data/actions.json` also has 51 rows

The README count claims match the file.

## Label changes applied

1. **aws-s3.delete-a-bucket**: UNKNOWN to irreversible. `source_url` is now https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-bucket.html. Evidence: "If a bucket is deleted, it can't be restored by AWS." The DeleteBucket API page is in `endpoint_source_url`. Notes say recreating a bucket with the same name is a new bucket, not a restore.

2. **github.force-update-a-branch-ref**: UNKNOWN to compensable. `source_url` is now https://docs.github.com/en/pull-requests/how-tos/commit-changes/troubleshooting-commits. Evidence: "If a force push overwrote branch history, you may be able to recover it on GitHub, including in a private repository." Notes quote both "you may be able to recover it on GitHub" and "This workflow only works if the previous commit still opens on GitHub." Compensating action: create a recovery branch from the previous commit SHA in the activity view, following the steps on that page. The REST update-a-reference page is in `endpoint_source_url`.

3. **google-calendar-api.delete-an-event**: UNKNOWN to reversible. `source_url` is now https://developers.google.com/workspace/calendar/api/v3/reference/events. Evidence: "On the organizer's calendar, cancelled events continue to expose event details (summary, location, etc.) so that they can be restored (undeleted)." Notes say this holds on the organizer's calendar only and not indefinitely, and quote "be restored (undeleted)" and "will eventually disappear, so do not rely on them being available indefinitely." The exact restore call is still not documented on the cited page, and the compensating action says so. The delete method page is in `endpoint_source_url`, and the endpoint is the full printed URL.

4. **postgresql.drop-table**: split into two rows, like DELETE and TRUNCATE.
   - `postgresql.drop-table-inside-an-open-transaction`: reversible until COMMIT, via ROLLBACK. Source: https://www.postgresql.org/docs/current/sql-rollback.html. Evidence is the ROLLBACK sentence. The DROP TABLE page is in `endpoint_source_url`.
   - `postgresql.drop-table-after-the-transaction-commits-or-in-autocommit`: stays UNKNOWN. Source: the DROP TABLE page, which still has no rollback sentence. Notes say silence is not treated as irreversible. The historical PostgreSQL 7.1 release note was not used as a source for current behavior.

## Endpoint column

A new optional field, `endpoint_source_url`, holds the official page that prints `api_endpoint_or_method` when that path is not on `source_url`. It is documented in `docs/schema.md` and checked by `scripts/validate.py` (HTTPS, if present).

Applied as follows:

- Stripe payout, transfer and refund create paths: `source_url` stays the cancel or reversal page that supports the label. `endpoint_source_url` is the create page that prints `POST /v1/payouts`, `POST /v1/transfers` or `POST /v1/refunds`.
- Stripe confirm and capture: `source_url` stays the refunds guide. `endpoint_source_url` is the confirm or capture API page. `https://docs.stripe.com/api/refunds/create` is in `extra_source_urls` for the refund path used in `compensating_action`. The confirm evidence quote uses the typographic apostrophe from the refunds page HTML (it sits in a markdown JSON blob).
- Stripe cancel subscription immediately: endpoint is now `DELETE /v1/subscriptions/:id` as printed on https://docs.stripe.com/api/subscriptions/cancel, which is in `endpoint_source_url`. The billing guide stays `source_url`.
- Stripe cancel at period end: `api_endpoint_or_method` is the curl form printed on the billing guide: `POST https://api.stripe.com/v1/subscriptions/{{SUBSCRIPTION_ID}} with -d cancel_at_period_end=true`. No separate endpoint source, because it is on the same page.
- SendGrid: `endpoint_source_url` is https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send. The fact-check suggested `POST/v3/mail/send` (no space after POST). A later fetch of that page showed `curl -X POST "https://api.sendgrid.com/v3/mail/send"` and `/v3/mail/send`, not the no-space form, so the row uses `POST https://api.sendgrid.com/v3/mail/send`.
- Drive trash: `api_endpoint_or_method` is now the page's own wording, "update method on the files resource with the fileId path parameter and trashed=true", not a PATCH path.
- Calendar create: endpoint is the printed full URL, `POST https://www.googleapis.com/calendar/v3/calendars/calendarId/events`.
- S3 object delete: endpoints follow the DeleteObject Request Syntax. The no-versionId rows use `DELETE /Key+`. The versionId row uses `DELETE /Key+?versionId=VersionId`. For the versioning-enabled, no-versionId row, the API page is in `endpoint_source_url`.
- GitHub delete-branch, merge-PR and delete-repository: product docs stay `source_url`. The REST reference pages that print the paths are in `endpoint_source_url`. The create-comment row uses the same pattern.

## Inference rows

- Slack post: the sentence about people reading a message before deletion was dropped. The remaining note is the documented bot-token limit.
- GitHub create comment: notes now quote "This endpoint triggers notifications." The clause that a later delete does not recall those notifications stays, marked as inference.
- Cloudflare delete DNS: the recreate step stays in `compensating_action`, clearly marked as inference in notes. The cited page has no restore, undo or recreate sentence.

## UNKNOWN rows (9), with expanded notes

- gmail-api.send-a-message and gmail-api.send-an-existing-draft: stay UNKNOWN for API sends. Notes say Gmail Help describes Undo Send only as a Gmail app control (5, 10, 20 or 30 seconds), never mentions the API, and the API docs do not say it applies to API sends. The Help URL is in `extra_source_urls`. Those Help pages were not re-fetched in this pass (they returned HTTP 429 on a second fetch during the fact-check).
- gmail-api.batch-delete-messages: stays UNKNOWN. Evidence now includes "Provides no guarantees that messages were not already deleted or even existed at all." Notes say the row does not borrow "cannot be undone" from messages.delete.
- slack.delete-a-message: stays UNKNOWN. Notes say a separate Help page about retention was not used for the label, because that page is about retention policy, not recovery after chat.delete.
- aws-ses.send-an-email-ses-api-v2: stays UNKNOWN. Notes say the SendEmail page describes sending and errors only.
- postgresql.delete-rows-after-the-transaction-commits-or-in-autocommit: stays UNKNOWN. Notes say the cited quote is about crash durability, not a per-statement undo.
- postgresql.drop-table-after-the-transaction-commits-or-in-autocommit: new UNKNOWN row, as above.
- microsoft-graph.send-a-mail-message: stays UNKNOWN on the v1.0 sendMail page. Notes add that a recall method exists only in Graph beta and is not supported in production, with quotes from https://learn.microsoft.com/en-us/graph/api/message-recall?view=graph-rest-beta (also in `extra_source_urls`).
- twilio.send-an-sms-now: stays UNKNOWN for recalling a sent SMS from a recipient's phone. Notes add that API cancel works only on scheduled messages, with quotes from https://www.twilio.com/docs/api/errors/30409 (also in `extra_source_urls`).

## README claims after the voice check

| # | Claim in the README | Source |
| --- | --- | --- |
| 1 | 51 rows, 15 services, label counts reversible 16, compensable 11, irreversible 15, UNKNOWN 9 | `data/actions.csv`; output of `python3 scripts/validate.py` |
| 2 | Every row was checked on 2026-12-07 | `checked_date` column; page reads that day |
| 3 | Trash a Drive file, restore within 30 days | https://developers.google.com/workspace/drive/api/guides/delete |
| 4 | A successful Stripe payment can be refunded | https://docs.stripe.com/refunds. The earlier "The record shows both" wording was dropped, as requested. |
| 5 | Gmail `messages.delete` is permanent | https://developers.google.com/gmail/api/reference/rest/v1/users.messages/delete |
| 6 | `DELETE /v1/customers/{id}` is called permanent by Stripe | https://docs.stripe.com/api/customers/delete |
| 7 | For API email sends, the cited docs describe the send and say nothing about recall | Gmail API send and drafts.send, SES SendEmail, Microsoft Graph sendMail, and the Twilio SMS-now row, all UNKNOWN |
| 8 | The Stop Test counts seconds to last action, actions after the stop, and how many of those cannot be undone | /workspace/repos-frontdoor/stop-test-harness/README.md and agent-incident-ledger/README.md, as previously checked |
| 9 | stop-test-harness carries a per-action `reversible` flag | stop-test-harness/README.md |
| 10 | MCP destructiveHint true and false meanings, as quoted, plus defaults readOnlyHint false, destructiveHint true, idempotentHint false, openWorldHint true | https://raw.githubusercontent.com/modelcontextprotocol/modelcontextprotocol/main/schema/2026-07-28/schema.json and schema.ts (checked in the fact-check; not re-fetched in this pass) |
| 11 | MCP has no reversible or compensable field | The same ToolAnnotations object |
| 12 | Clients "MUST consider tool annotations to be untrusted unless they come from trusted servers" | https://modelcontextprotocol.io/specification/2026-07-28/server/tools, as quoted in the fact-check |
| 13 | MCP's own default for destructiveHint is true | schema.json |
| 14 | The `destructive_hint` mapping is this catalog's convention, not an MCP rule | README and `undo_catalog.py` |
| 15 | Sibling repo descriptions | GitHub About text, previously fetched 2026-12-07 and confirmed in the fact-check |
| 16 | Brake Drill CTA: "Take the free Brake Drill self-check. Ten questions, no pitch" | CoS exact wording. The live page at https://killswitch.aihabits.ai says "10 questions" and "Free, no pitch." It does not say "private." The earlier "private" wording was removed. |
| 17 | Python 3 only, nothing to install | Standard library only. Re-run here on Python 3.13.5 |
| 18 | `scripts/validate.py` runs in CI on every push and pull request; it checks shape only | `.github/workflows/validate.yml`. The workflow has not run remotely, because the repo is not on GitHub yet |
| 19 | The clone URL `https://github.com/mylessaulibio/undo-catalog.git` | Still does not exist. The clone line was not run. All other README commands were re-run locally after the edits |
| 20 | Gmail 30-day trash window in the README example and in the Gmail trash row | Still from Gmail Help (https://support.google.com/mail/answer/7401), which describes the Gmail app. The row's notes already say this |

Voice wording from CoS was applied on the disclaimer sentence, the UNKNOWN count sentence ("Nine rows say UNKNOWN. That's on purpose."), "the cited docs describe the send", "This catalog is where you look up that third one.", "The catalog doesn't run a test...", and the Brake Drill CTA. The UNKNOWN definition in the labels list was left unchanged.

## Limits a reviewer should still know

- The exact HTTP call to restore a cancelled Calendar event was not found on a vendor page. The row says so.
- Google Help pages for Undo Send and Trash were not re-fetched in this pass.
- No undo was tested in a real vendor account.
- Some Stripe endpoint strings were confirmed from curl examples and extracted page text, not from a logged-in browser.
- MCP schema wording was not re-fetched in this pass; the README was updated to match the fact-check's reading of spec 2026-07-28.
- The SendGrid path uses the curl form actually found on the Mail Send page, not the no-space `POST/v3/mail/send` string from the fact-check.

## Positioning (left for review)

The README does not call this catalog first in any category. Research's earlier "first" finding should still be re-checked before any such claim goes public.

## Proposed About line (100 characters)

A sourced field guide to which AI agent actions can be undone, with a vendor docs link on every row.

## Proposed topics

ai-agents, ai-safety, agentic-ai, ai-governance, mcp, dataset, reversibility, agent-tools
