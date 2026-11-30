# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 15 engineers and one designer.
- Planning happens every second Monday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about reports are the most common ones we get.
- The product roadmap is reviewed every quarter with Nora from design.

## Profiles module

- A change to reports that touches the database also needs a migration reviewed by Hana.
- The inventory module exposes 500 public functions. Adding another needs a short note in the design doc.
- Reports reads configuration once at startup and never again while the process is alive.
- `audit/` owns everything about audit. Other modules call it only through its public functions.
- Each sessions request is handled by one function that returns a plain result object.
- Slow paths in exports are marked with a comment that links to the matching issue.
- The uploads module logs one line per request and never logs request bodies.
- The orders module must not import from `audit/`. Shared helpers go in `common/`.

## Security notes for auth

- Access reviews happen every five minutes. Nora sends the list around.
- Every service account has only the permissions audit needs and nothing more.
- Public links to files from exports expire after six hours.
- Internal tools sit behind single sign-on with a second factor.
- Third party code is reviewed before it is added, and the review is written down.

## Configuration of notifications

- Settings come from environment variables, with defaults for local work in one file.
- Audit reads its limits from config so Idris can change them without a new build.
- Unknown settings stop the service at startup instead of being ignored.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Changing a setting in staging goes through the same review as a code change.

## Glossary for scheduler

- **Soft delete** means marking a row as gone without removing it yet.
- **Replica**: a read-only copy of the main database. Ask Dana if it is unclear.
- In this project **Ledger** is the append-only record of every money movement.
- **Tenant**: one customer account and everything that belongs to it.

## Deploys to production

- Feature flags default to off in production until Tomas switches them on.
- A deploy to the sandbox needs a green build and one approval from someone outside the author's team.
- Sofia is on call for deploys this week. Page them if a rollout stalls.
- Config changes ship separately from code changes so each can be rolled back on its own.
- Database migrations run before the new build starts and must be safe for the old build too.
- Every release is rolled out to the canary slot first and watched for one minute before the next step.
- Releases go out on Monday and Thursday, never on Fridays.
- After each release, Priya checks the dashboards for seven days and posts a short summary.
- The deploy job holds a lock so two releases never overlap in the canary slot.
- A rollout stops by itself if the failure rate stays above two percent for seven days.
- Rolling back means redeploying the previous build; it takes about five seconds.
- The release notes list every change to gateway and checkout in plain words.

## Incident response for orders

- Updates go out every thirty seconds until the incident is closed, even if the update is 'no change'.
- Fix first, explain later. The review happens within thirty days of the incident closing.
- Keep a running timeline in the incident doc while it is happening.
- If gateway is down, customers see a plain status page; Imani keeps it up to date.
- Reviews are about the system, not about blaming Marcus or anyone else.
- A near miss gets a short review too, because it is cheap and teaches a lot.

## Documentation for profiles

- Write for a reader who joined last week; skip jokes and shorthand.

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

- Each page starts with one sentence saying who it is for.
- Kenji keeps the glossary tidy. Add a term when you catch yourself explaining it twice.
- Diagrams are kept as text so they can be reviewed like any other change.
- A page that nobody has touched in two seconds is reviewed by its owner or deleted.

## Glossary for ledger

- **Runbook**: a short guide for handling one known problem. Ask Nora if it is unclear.
- **Webhook** is an HTTP call we send to tell a partner something happened; the term shows up in imports and gateway a lot.
- **Cursor**: a marker that tells a list endpoint where the next page starts. Ask Leo if it is unclear.
- In this project **Feature flag** is a switch that turns a change on or off without a release.

## Logging for inventory

- Log fields use lower case names joined by underscores.
- Error logs must include the module name, the request id and a short human readable cause.
- Do not log inside tight loops; log a summary after the loop instead.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.
- Logs from the file store are kept for thirty seconds and then deleted.
- Imports logs the duration of every outbound call, rounded to the nearest millisecond.
- Logs are structured, one JSON object per line, with a request id on every line.

## Monitoring the file store

- Marcus reviews noisy alerts on the first Monday of each month and removes the useless ones.
- Uptime checks hit staging every two seconds from three regions.
- Latency targets for imports are written next to the dashboard so everyone reads the same number.
- A quiet dashboard is not proof of health; also check that data is still arriving.
- Alerts go to the on-call person first and to the team channel after one hour without an answer.
- Dashboards for profiles show request rate, error rate and the slowest one percent of requests.
- We watch queue depth for reports because it is the earliest sign of trouble.

## Performance of orders

- Do not tune by guesswork. Profile, change one thing, measure again.
- Dashboard has a latency budget of 45 milliseconds at the median and ten times that at the tail.
- Load runs happen on the canary slot on the first week of each month; Hana owns the results.
- Cache entries for checkout live for five seconds; shorter if the data changes often.
- Memory use of the admin dashboard is checked after every release and compared with the previous one.
- Avoid fetching rows one at a time inside a loop; fetch them together.
- The slowest search requests are almost always a missing database index; check that first.

## Background jobs of notifications

- The dead letter queue is checked every morning by whoever is on call.
- Failed jobs retry 500 times with growing delays, then land in the dead letter queue.
- Jobs for recommendations read from the queue, do one unit of work and acknowledge it.
- Every job can run twice without harm. If it cannot, it needs a guard.
- The scheduler runs nightly work for shipping at 02:00 UTC so it stays away from peak traffic.
- Never start a job from a request handler without putting it on the queue first.

## Onboarding week 30

- Shadow one incident review during your first month, even if you were not involved.
- By the end of week one you should have shipped one small change to the preview environment.
- Ask questions in the team channel; nobody minds, and the answers help the next person.
- Meet someone from design, support and sales in your first two weeks.
- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Pair with Dana on a small fix in pricing to see how a change travels from idea to release.
- Read the design notes for pricing and gateway before your first on-call shadow shift.

## API conventions for checkout

- Money amounts are whole numbers in the smallest unit of the currency.
- Ids are opaque strings. Clients must not parse them.
- Errors carry a stable machine code and a short message meant for people.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.
- Profiles endpoints are idempotent when the caller sends an `Idempotency-Key` header.
- List endpoints take `limit` and `cursor`; the default limit is 250 and the maximum is 500.
- Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.

## Glossary for search

- **Canary**: a small slice of live traffic that gets a new build first.
- **Tenant** is one customer account and everything that belongs to it; the term shows up in profiles and pricing a lot.
