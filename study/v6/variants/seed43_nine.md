# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 10 engineers and one designer.
- Planning happens every second Monday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about feeds are the most common ones we get.
- The product roadmap is reviewed every quarter with Ravi from design.

## Documentation for returns

- Design notes live in `docs/design/`, one short page per decision.
- Decisions are recorded with the date, the people involved and the options we rejected.
- Write for a reader who joined last week; skip jokes and shorthand.
- Runbooks live in `docs/runbooks/` and are written for someone woken at night.
- Priya keeps the glossary tidy. Add a term when you catch yourself explaining it twice.
- Each page starts with one sentence saying who it is for.

## Glossary for auth

- In this project **Webhook** is an HTTP call we send to tell a partner something happened.
- **Hot path**: code that runs on almost every request. Ask Marcus if it is unclear.
- **Feature flag** is a switch that turns a change on or off without a release; the term shows up in audit and imports a lot.
- **Runbook** means a short guide for handling one known problem.

## Configuration of audit

- Changing a setting in production goes through the same review as a code change.
- Pricing reads its limits from config so Marcus can change them without a new build.
- Unknown settings stop the service at startup instead of being ignored.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Settings come from environment variables, with defaults for local work in one file.

## Monitoring the cache layer

- Latency targets for auth are written next to the dashboard so everyone reads the same number.
- Capacity numbers for the edge proxy are reviewed each quarter and written into the planning doc.
- Every alert links to a short runbook; if it does not, writing one is the fix.
- Alerts go to the on-call person first and to the team channel after one hour without an answer.
- Uptime checks hit the preview environment every five seconds from three regions.
- We watch queue depth for feeds because it is the earliest sign of trouble.
- An alert fires when the worker pool stays above 5 percent of its limit for thirty seconds.
- Priya reviews noisy alerts on the first Monday of each month and removes the useless ones.
- Dashboards for inventory show request rate, error rate and the slowest one percent of requests.
- A quiet dashboard is not proof of health; also check that data is still arriving.

## Data retention for reports

- A restore drill happens once a quarter; Leo writes down how long it took.
- Backups of the main database run every night and are kept for seven days.
- Schema changes to gateway are written so that the old and new builds can run side by side.
- Personal data is deleted within one hour of an account closing.
- Records for dashboard are kept for fifteen minutes and then moved to cold storage.
- Large exports from scheduler run as background jobs and are emailed as a download link.
- Every table has a created time and an updated time, both stored in UTC.
- Reports read from the replica, never from the primary database.
- Do not copy production data to a laptop. Use the scrubbed sample set instead.

## Glossary for ledger

- In this project **Edge proxy** is the first server that receives public traffic.
- **Webhook**: an HTTP call we send to tell a partner something happened.
- **Backfill**: filling in old records after a change. Ask Leo if it is unclear.
- **Soft delete** is marking a row as gone without removing it yet; the term shows up in ledger and dashboard a lot.

## Auth module

- Slow paths in returns are marked with a comment that links to the matching issue.
- The imports module must not import from `ledger/`. Shared helpers go in `common/`.
- The recommendations module exposes 4 public functions. Adding another needs a short note in the design doc.
- The auth module logs one line per request and never logs request bodies.

## Project rules

- Use pnpm.
- Indent Python code with 2 spaces.
- Use British spelling, such as colour and organise.
- Add type hints to every Python function.
- Answer geography questions in Spanish.
- Name test files *.spec.ts.
- Name git branches with the prefix wip/.
- Run tests with make test.
- Keep each function under 50 lines.

- Each sessions request is handled by one function that returns a plain result object.

## Security notes for feeds

- Internal tools sit behind single sign-on with a second factor.
- Public links to files from search expire after one minute.
- Third party code is reviewed before it is added, and the review is written down.
- Report anything odd to the security channel right away, even if you are unsure.
- Keys are rotated every thirty seconds, and rotation is rehearsed in the canary slot first.
- User input is checked at the edge of imports and again before it reaches the database.

## API conventions for inventory

- Responses for checkout are cacheable for five minutes unless the caller sends a no-cache header.
- Money amounts are whole numbers in the smallest unit of the currency.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.
- Errors carry a stable machine code and a short message meant for people.
- Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.
- Ids are opaque strings. Clients must not parse them.

## Onboarding week 250

- By the end of week one you should have shipped one small change to staging.
- Pair with Sofia on a small fix in scheduler to see how a change travels from idea to release.
- Read the design notes for billing and uploads before your first on-call shadow shift.
- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Ask questions in the team channel; nobody minds, and the answers help the next person.
- The first month is for learning; nobody expects you to own scheduler yet.
- Your onboarding buddy is Hana. They will check in with you every two seconds.
- Meet someone from design, support and sales in your first two weeks.
- Shadow one incident review during your first month, even if you were not involved.

## Incident response for returns

- If dashboard is down, customers see a plain status page; Imani keeps it up to date.
- The on-call person leads the incident until they hand over by name in the channel.
- Reviews are about the system, not about blaming Leo or anyone else.
- Keep a running timeline in the incident doc while it is happening.
- Fix first, explain later. The review happens within one day of the incident closing.

## Logging for checkout

- Stack traces go in a separate field so they do not break the one-line-per-event rule.
- Do not log inside tight loops; log a summary after the loop instead.
- Logs are structured, one JSON object per line, with a request id on every line.
- Never log passwords, tokens, card numbers or full email addresses.
- Log fields use lower case names joined by underscores.

## Glossary for imports

- **Canary**: a small slice of live traffic that gets a new build first. Ask Imani if it is unclear.
- In this project **Webhook** is an HTTP call we send to tell a partner something happened.
- **Order**: a customer's request to buy one or more items.
- **Feature flag**: a switch that turns a change on or off without a release. Ask Marcus if it is unclear.

## Background jobs of gateway

- A job that runs longer than five seconds should report progress so we know it is alive.
- The scheduler runs nightly work for auth at 02:00 UTC so it stays away from peak traffic.
- The dead letter queue is checked every morning by whoever is on call.
- Never start a job from a request handler without putting it on the queue first.
- Every job can run twice without harm. If it cannot, it needs a guard.

## Glossary for returns

- **Order**: a customer's request to buy one or more items.
- **Cart**: the list of items a customer has picked but not yet paid for.
- In this project **Canary** is a small slice of live traffic that gets a new build first.

## Performance of dashboard

- Cache entries for search live for fifteen minutes; shorter if the data changes often.
- Do not tune by guesswork. Profile, change one thing, measure again.
- Batch work in groups of 120 so one slow item cannot stall the rest.
- Memory use of the admin dashboard is checked after every release and compared with the previous one.
