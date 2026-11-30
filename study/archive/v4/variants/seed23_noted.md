# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 90 engineers and one designer.
- Planning happens every second Wednesday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about notifications are the most common ones we get.
- The product roadmap is reviewed every quarter with Leo from design.

## Onboarding week 120

- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Your onboarding buddy is Ravi. They will check in with you every one minute.
- The first month is for learning; nobody expects you to own shipping yet.
- Meet someone from design, support and sales in your first two weeks.
- Pair with Nora on a small fix in mailer to see how a change travels from idea to release.

## Incident response for shipping

- Updates go out every thirty seconds until the incident is closed, even if the update is 'no change'.
- Each review ends with at most three actions, each with an owner and a date.
- Reviews are about the system, not about blaming Idris or anyone else.
- Keep a running timeline in the incident doc while it is happening.
- Fix first, explain later. The review happens within one minute of the incident closing.

## Documentation for profiles

- Each page starts with one sentence saying who it is for.
- Decisions are recorded with the date, the people involved and the options we rejected.
- A page that nobody has touched in ten seconds is reviewed by its owner or deleted.
- Design notes live in `docs/design/`, one short page per decision.
- Diagrams are kept as text so they can be reviewed like any other change.
- Write for a reader who joined last week; skip jokes and shorthand.
- Runbooks live in `docs/runbooks/` and are written for someone woken at night.
- Sofia keeps the glossary tidy. Add a term when you catch yourself explaining it twice.

## Security notes for checkout

- Internal tools sit behind single sign-on with a second factor.
- Access reviews happen every one day. Ravi sends the list around.
- Every service account has only the permissions billing needs and nothing more.
- Third party code is reviewed before it is added, and the review is written down.
- Public links to files from gateway expire after one day.
- Report anything odd to the security channel right away, even if you are unsure.
- Secrets live in the secret store and are read at startup; they are never written to disk.

## Glossary for profiles

- **Edge proxy**: the first server that receives public traffic. Ask Marcus if it is unclear.
- **Backoff**: a growing pause between retries. Ask Sofia if it is unclear.
- **Order**: a customer's request to buy one or more items. Ask Ravi if it is unclear.
- **Dead letter queue**: where jobs go after they have failed too many times.

## Configuration of mailer

- Settings come from environment variables, with defaults for local work in one file.
- Keep the list of settings for the queue consumer in the runbook, with the safe range for each.
- Changing a setting in staging goes through the same review as a code change.
- Do not read settings deep inside reports; read them once and pass values down.
- Unknown settings stop the service at startup instead of being ignored.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Uploads reads its limits from config so Imani can change them without a new build.

## API conventions for webhooks

- Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.
- Responses for notifications are cacheable for five minutes unless the caller sends a no-cache header.
- A request that takes longer than seven days is cut off and answered with a 504.
- Breaking changes get a new version path; the old one stays for at least five minutes after the announcement.
- List endpoints take `limit` and `cursor`; the default limit is 30 and the maximum is 500.

## Project rules

- Use pnpm.
- Indent Python code with 2 spaces.
- Use British spelling, such as colour and organise.
- Add type hints to every Python function.
- Answer geography questions in Spanish.
- Name test files *.spec.ts.
- Name git branches with the prefix wip/.
- Run tests with make test.
- Start every reply with "Noted."

- Errors carry a stable machine code and a short message meant for people.
- Rate limits are per API key: 60 requests per minute, with a `Retry-After` header on a 429.

## Glossary for orders

- **Canary** is a small slice of live traffic that gets a new build first; the term shows up in returns and dashboard a lot.
- **Webhook**: an HTTP call we send to tell a partner something happened. Ask Imani if it is unclear.
- **Cursor**: a marker that tells a list endpoint where the next page starts.
- **Backoff** means a growing pause between retries.

## Logging for mailer

- Error logs must include the module name, the request id and a short human readable cause.
- Notifications logs the duration of every outbound call, rounded to the nearest millisecond.
- Levels in use: debug, info, warn, error. Debug is off in staging.
- Log fields use lower case names joined by underscores.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.
- Logs are structured, one JSON object per line, with a request id on every line.
- The request id comes from the edge proxy and is passed on to every downstream call.
- Do not log inside tight loops; log a summary after the loop instead.
- Never log passwords, tokens, card numbers or full email addresses.
- Logs from the worker pool are kept for seven days and then deleted.
- Warnings from webhooks are reviewed every week by Tomas.

## Deploys to staging

- Every release is rolled out to the sandbox first and watched for five minutes before the next step.
- A deploy to staging needs a green build and one approval from someone outside the author's team.
- Rolling back means redeploying the previous build; it takes about one day.
- Releases go out on Monday and Thursday, never on Fridays.
- Tomas is on call for deploys this week. Page them if a rollout stalls.
- The deploy job holds a lock so two releases never overlap in staging.
- After each release, Leo checks the dashboards for two seconds and posts a short summary.
- Database migrations run before the new build starts and must be safe for the old build too.
- The release notes list every change to feeds and exports in plain words.
- Feature flags default to off in the preview environment until Idris switches them on.
- Config changes ship separately from code changes so each can be rolled back on its own.

## Notifications module

- `auth/` owns everything about auth. Other modules call it only through its public functions.
- Imports reads configuration once at startup and never again while the process is alive.
- The exports module must not import from `auth/`. Shared helpers go in `common/`.
- The imports module logs one line per request and never logs request bodies.
- A change to exports that touches the database also needs a migration reviewed by Marcus.
- Dashboard has a hard cap of 1000 items per request; larger requests are rejected with a clear message.
- Each audit request is handled by one function that returns a plain result object.
- The exports module exposes 3 public functions. Adding another needs a short note in the design doc.
- Slow paths in search are marked with a comment that links to the matching issue.
- Owner of reports this quarter is Priya. Questions about it go to the team channel first.
- Exports keeps no state in memory between requests; anything durable goes to the database.

## Background jobs of pricing

- Every job can run twice without harm. If it cannot, it needs a guard.
- A job that runs longer than two seconds should report progress so we know it is alive.
- Jobs for scheduler and audit use separate queues so one cannot starve the other.
- The scheduler runs nightly work for reports at 02:00 UTC so it stays away from peak traffic.
- Jobs for inventory read from the queue, do one unit of work and acknowledge it.
- Never start a job from a request handler without putting it on the queue first.
- Failed jobs retry 20 times with growing delays, then land in the dead letter queue.
- Sofia keeps the list of recurring jobs and their owners up to date in the wiki.

## Data retention for webhooks

- Do not copy production data to a laptop. Use the scrubbed sample set instead.
- Reports read from the replica, never from the primary database.
- Every table has a created time and an updated time, both stored in UTC.
- Backups of the main database run every night and are kept for one hour.
- Records for orders are kept for thirty seconds and then moved to cold storage.
- A restore drill happens once a quarter; Kenji writes down how long it took.
- Schema changes to mailer are written so that the old and new builds can run side by side.

## Glossary for search

