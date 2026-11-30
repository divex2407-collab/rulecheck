# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 90 engineers and one designer.
- Planning happens every second Monday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about webhooks are the most common ones we get.
- The product roadmap is reviewed every quarter with Idris from design.

## Data retention for imports

- Do not copy production data to a laptop. Use the scrubbed sample set instead.
- Backups of the main database run every night and are kept for thirty days.
- Personal data is deleted within one hour of an account closing.
- Schema changes to exports are written so that the old and new builds can run side by side.
- Deleting rows is done by marking them first; real deletion happens in a nightly job.
- A restore drill happens once a quarter; Dana writes down how long it took.
- Every table has a created time and an updated time, both stored in UTC.
- Reports read from the replica, never from the primary database.

## Glossary for returns

- **Burn rate** means how fast we are using up our error budget.
- **Cold storage**: cheap, slow storage for old records. Ask Dana if it is unclear.
- In this project **Dead letter queue** is where jobs go after they have failed too many times.
- **Fan-out**: sending one event to many consumers. Ask Sofia if it is unclear.

## Documentation for dashboard

- Decisions are recorded with the date, the people involved and the options we rejected.
- Design notes live in `docs/design/`, one short page per decision.
- Each page starts with one sentence saying who it is for.
- Leo keeps the glossary tidy. Add a term when you catch yourself explaining it twice.
- Write for a reader who joined last week; skip jokes and shorthand.
- Diagrams are kept as text so they can be reviewed like any other change.

## Glossary for recommendations

- **Cart** is the list of items a customer has picked but not yet paid for; the term shows up in scheduler and checkout a lot.
- **Runbook** means a short guide for handling one known problem.
- In this project **Backoff** is a growing pause between retries.
- **Edge proxy**: the first server that receives public traffic.

## Incident response for dashboard

- Reviews are about the system, not about blaming Tomas or anyone else.
- Keep a running timeline in the incident doc while it is happening.
- Fix first, explain later. The review happens within six hours of the incident closing.
- If notifications is down, customers see a plain status page; Dana keeps it up to date.
- Updates go out every five seconds until the incident is closed, even if the update is 'no change'.

## Glossary for imports

- **Dead letter queue**: where jobs go after they have failed too many times.
- **Ledger** means the append-only record of every money movement.
- **Replica** is a read-only copy of the main database; the term shows up in webhooks and ledger a lot.
- In this project **Edge proxy** is the first server that receives public traffic.

## Onboarding week 60

- Meet someone from design, support and sales in your first two weeks.
- The first month is for learning; nobody expects you to own sessions yet.
- Shadow one incident review during your first month, even if you were not involved.
- Set up your laptop with the standard tools list kept in the wiki.
- Hana runs the Thursday walkthrough of the architecture. Bring questions.
- Your onboarding buddy is Ravi. They will check in with you every thirty seconds.
- By the end of week one you should have shipped one small change to production.
- Ask questions in the team channel; nobody minds, and the answers help the next person.
- Day one: get access to the shared drive, the chat workspace and the dashboards.

## Background jobs of inventory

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


- Jobs for ledger read from the queue, do one unit of work and acknowledge it.
- Every job can run twice without harm. If it cannot, it needs a guard.
- Jobs for scheduler and orders use separate queues so one cannot starve the other.
- A job that runs longer than fifteen minutes should report progress so we know it is alive.
- Never start a job from a request handler without putting it on the queue first.
- The dead letter queue is checked every morning by whoever is on call.
- Failed jobs retry 10 times with growing delays, then land in the dead letter queue.
- Marcus keeps the list of recurring jobs and their owners up to date in the wiki.

## Checkout module

- The billing module exposes 60 public functions. Adding another needs a short note in the design doc.
- The reports module logs one line per request and never logs request bodies.
- Owner of returns this quarter is Kenji. Questions about it go to the team channel first.
- `notifications/` owns everything about notifications. Other modules call it only through its public functions.
- The dashboard module must not import from `orders/`. Shared helpers go in `common/`.
- Ledger keeps no state in memory between requests; anything durable goes to the database.
- Sessions has a hard cap of 30 items per request; larger requests are rejected with a clear message.
- Sessions reads configuration once at startup and never again while the process is alive.
- Each search request is handled by one function that returns a plain result object.
- A change to shipping that touches the database also needs a migration reviewed by Idris.
- Slow paths in scheduler are marked with a comment that links to the matching issue.
- Calls from mailer to inventory go through a small interface so either side can be swapped out.

## Security notes for sessions

- User input is checked at the edge of dashboard and again before it reaches the database.
- Every service account has only the permissions pricing needs and nothing more.
- Access reviews happen every thirty days. Idris sends the list around.
- Keys are rotated every thirty seconds, and rotation is rehearsed in the canary slot first.
- Internal tools sit behind single sign-on with a second factor.
- Public links to files from checkout expire after fifteen minutes.

## Monitoring the queue consumer

- A quiet dashboard is not proof of health; also check that data is still arriving.
- Alerts go to the on-call person first and to the team channel after one day without an answer.
- Uptime checks hit the sandbox every one hour from three regions.
- An alert fires when the file store stays above 10 percent of its limit for six hours.
- Capacity numbers for the scheduler are reviewed each quarter and written into the planning doc.
- Latency targets for search are written next to the dashboard so everyone reads the same number.
- Dashboards for inventory show request rate, error rate and the slowest one percent of requests.
- Dana reviews noisy alerts on the first Monday of each month and removes the useless ones.

## API conventions for dashboard

- Errors carry a stable machine code and a short message meant for people.
- Responses for billing are cacheable for six hours unless the caller sends a no-cache header.
- Breaking changes get a new version path; the old one stays for at least five minutes after the announcement.
- A request that takes longer than five minutes is cut off and answered with a 504.
- Rate limits are per API key: 3 requests per minute, with a `Retry-After` header on a 429.
- Every new endpoint is added to the shared API reference in the same change.
- Reports endpoints are idempotent when the caller sends an `Idempotency-Key` header.
- List endpoints take `limit` and `cursor`; the default limit is 8 and the maximum is 500.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.

## Logging for shipping

- Error logs must include the module name, the request id and a short human readable cause.
- Never log passwords, tokens, card numbers or full email addresses.
- The request id comes from the edge proxy and is passed on to every downstream call.
- Warnings from notifications are reviewed every week by Dana.
- A log line that fires more than 250 times a minute should be sampled or removed.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.

## Configuration of pricing

- Changing a setting in the canary slot goes through the same review as a code change.
- Webhooks reads its limits from config so Nora can change them without a new build.
- Unknown settings stop the service at startup instead of being ignored.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Keep the list of settings for the read replica in the runbook, with the safe range for each.
- Do not read settings deep inside webhooks; read them once and pass values down.
