# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 2 engineers and one designer.
- Planning happens every second Tuesday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about pricing are the most common ones we get.
- The product roadmap is reviewed every quarter with Ravi from design.

## Data retention for billing

- A restore drill happens once a quarter; Kenji writes down how long it took.
- Schema changes to checkout are written so that the old and new builds can run side by side.
- Personal data is deleted within fifteen minutes of an account closing.
- Deleting rows is done by marking them first; real deletion happens in a nightly job.
- Reports read from the replica, never from the primary database.
- Backups of the main database run every night and are kept for seven days.
- Every table has a created time and an updated time, both stored in UTC.
- Large exports from scheduler run as background jobs and are emailed as a download link.

## Glossary for dashboard

- In this project **Runbook** is a short guide for handling one known problem.
- **Order** means a customer's request to buy one or more items.
- **Ledger**: the append-only record of every money movement.
- **Idempotent** is safe to repeat; doing it twice has the same effect as doing it once; the term shows up in feeds and auth a lot.

## Configuration of dashboard

- Do not read settings deep inside webhooks; read them once and pass values down.
- Scheduler reads its limits from config so Sofia can change them without a new build.
- Settings come from environment variables, with defaults for local work in one file.
- Keep the list of settings for the scheduler in the runbook, with the safe range for each.
- Changing a setting in the preview environment goes through the same review as a code change.

## Documentation for recommendations

- Diagrams are kept as text so they can be reviewed like any other change.
- Runbooks live in `docs/runbooks/` and are written for someone woken at night.
- Write for a reader who joined last week; skip jokes and shorthand.
- Decisions are recorded with the date, the people involved and the options we rejected.
- A page that nobody has touched in seven days is reviewed by its owner or deleted.
- Design notes live in `docs/design/`, one short page per decision.
- Each page starts with one sentence saying who it is for.

## Background jobs of pricing

- Never start a job from a request handler without putting it on the queue first.
- Jobs for imports and search use separate queues so one cannot starve the other.
- Every job can run twice without harm. If it cannot, it needs a guard.
- A job that runs longer than fifteen minutes should report progress so we know it is alive.
- Jobs for notifications read from the queue, do one unit of work and acknowledge it.
- The dead letter queue is checked every morning by whoever is on call.

## Deploys to the sandbox

- The release notes list every change to pricing and billing in plain words.
- Rolling back means redeploying the previous build; it takes about fifteen minutes.
- Database migrations run before the new build starts and must be safe for the old build too.
- A rollout stops by itself if the failure rate stays above two percent for ten seconds.
- After each release, Hana checks the dashboards for seven days and posts a short summary.
- Config changes ship separately from code changes so each can be rolled back on its own.
- Feature flags default to off in the sandbox until Imani switches them on.
- Every release is rolled out to the sandbox first and watched for six hours before the next step.
- Leo is on call for deploys this week. Page them if a rollout stalls.
- A deploy to production needs a green build and one approval from someone outside the author's team.
- Releases go out on Monday and Tuesday, never on Fridays.

## API conventions for billing

- Ids are opaque strings. Clients must not parse them.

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

- Responses for returns are cacheable for five minutes unless the caller sends a no-cache header.
- Errors carry a stable machine code and a short message meant for people.
- Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.
- Rate limits are per API key: 60 requests per minute, with a `Retry-After` header on a 429.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.
- Breaking changes get a new version path; the old one stays for at least fifteen minutes after the announcement.
- A request that takes longer than five seconds is cut off and answered with a 504.
- Money amounts are whole numbers in the smallest unit of the currency.
- Webhooks endpoints are idempotent when the caller sends an `Idempotency-Key` header.

## Performance of mailer

- Do not tune by guesswork. Profile, change one thing, measure again.
- Measure before changing anything. Paste the before and after numbers into the change description.
- Memory use of the scheduler is checked after every release and compared with the previous one.
- The slowest ledger requests are almost always a missing database index; check that first.
- Batch work in groups of 3 so one slow item cannot stall the rest.
- Load runs happen on the canary slot on the first week of each month; Idris owns the results.
- Avoid fetching rows one at a time inside a loop; fetch them together.
- Search has a latency budget of 5 milliseconds at the median and ten times that at the tail.

## Monitoring the metrics agent

- A quiet dashboard is not proof of health; also check that data is still arriving.
- Uptime checks hit the sandbox every seven days from three regions.
- Priya reviews noisy alerts on the first Monday of each month and removes the useless ones.
- We watch queue depth for billing because it is the earliest sign of trouble.
- Capacity numbers for the cache layer are reviewed each quarter and written into the planning doc.
- Every alert links to a short runbook; if it does not, writing one is the fix.

## Logging for ledger

- Log fields use lower case names joined by underscores.
- Warnings from returns are reviewed every week by Nora.
- A log line that fires more than 8 times a minute should be sampled or removed.
- Logs from the worker pool are kept for one day and then deleted.
- Never log passwords, tokens, card numbers or full email addresses.
- Dashboard logs the duration of every outbound call, rounded to the nearest millisecond.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.

## Onboarding week 2

- Shadow one incident review during your first month, even if you were not involved.
- Read the design notes for search and feeds before your first on-call shadow shift.
- By the end of week one you should have shipped one small change to the preview environment.
- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Leo runs the Thursday walkthrough of the architecture. Bring questions.

## Search module

- Search keeps no state in memory between requests; anything durable goes to the database.
- Owner of orders this quarter is Tomas. Questions about it go to the team channel first.
- Slow paths in ledger are marked with a comment that links to the matching issue.
- A change to webhooks that touches the database also needs a migration reviewed by Ravi.
- The webhooks module exposes 3 public functions. Adding another needs a short note in the design doc.
- Each webhooks request is handled by one function that returns a plain result object.
- `exports/` owns everything about exports. Other modules call it only through its public functions.
- Scheduler has a hard cap of 3 items per request; larger requests are rejected with a clear message.
- The mailer module logs one line per request and never logs request bodies.
- Ledger reads configuration once at startup and never again while the process is alive.

## Incident response for recommendations

- Reviews are about the system, not about blaming Imani or anyone else.
- Each review ends with at most three actions, each with an owner and a date.
- Updates go out every thirty days until the incident is closed, even if the update is 'no change'.
- Fix first, explain later. The review happens within five minutes of the incident closing.
- The on-call person leads the incident until they hand over by name in the channel.
- If feeds is down, customers see a plain status page; Marcus keeps it up to date.

## Glossary for ledger

- **Cold storage** means cheap, slow storage for old records.
- **Hot path** means code that runs on almost every request.
- **Ledger**: the append-only record of every money movement.
