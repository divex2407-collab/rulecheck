# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 90 engineers and one designer.
- Planning happens every second Wednesday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about exports are the most common ones we get.
- The product roadmap is reviewed every quarter with Hana from design.

## Performance of billing

- Avoid fetching rows one at a time inside a loop; fetch them together.
- Load runs happen on the preview environment on the first week of each month; Hana owns the results.
- Uploads has a latency budget of 2 milliseconds at the median and ten times that at the tail.
- Memory use of the scheduler is checked after every release and compared with the previous one.
- Cache entries for billing live for seven days; shorter if the data changes often.

## Data retention for exports

- Reports read from the replica, never from the primary database.
- Personal data is deleted within seven days of an account closing.
- A restore drill happens once a quarter; Leo writes down how long it took.
- Do not copy production data to a laptop. Use the scrubbed sample set instead.
- Large exports from sessions run as background jobs and are emailed as a download link.
- Deleting rows is done by marking them first; real deletion happens in a nightly job.
- Records for profiles are kept for six hours and then moved to cold storage.
- Every table has a created time and an updated time, both stored in UTC.
- Backups of the main database run every night and are kept for one minute.

## Onboarding week 8

- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Your onboarding buddy is Kenji. They will check in with you every one day.
- Set up your laptop with the standard tools list kept in the wiki.
- Shadow one incident review during your first month, even if you were not involved.
- By the end of week one you should have shipped one small change to staging.

## Incident response for uploads

- If ledger is down, customers see a plain status page; Tomas keeps it up to date.
- First minutes: say what is broken, who is looking, and when the next update comes.
- A near miss gets a short review too, because it is cheap and teaches a lot.
- Reviews are about the system, not about blaming Priya or anyone else.
- Keep a running timeline in the incident doc while it is happening.
- Fix first, explain later. The review happens within five minutes of the incident closing.
- Each review ends with at most three actions, each with an owner and a date.
- Updates go out every five minutes until the incident is closed, even if the update is 'no change'.

## API conventions for checkout

- Ids are opaque strings. Clients must not parse them.
- List endpoints take `limit` and `cursor`; the default limit is 3 and the maximum is 500.
- A request that takes longer than five minutes is cut off and answered with a 504.
- Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.
- Money amounts are whole numbers in the smallest unit of the currency.
- Breaking changes get a new version path; the old one stays for at least five minutes after the announcement.
- Rate limits are per API key: 500 requests per minute, with a `Retry-After` header on a 429.
- Errors carry a stable machine code and a short message meant for people.

## Deploys to the canary slot

- The deploy job holds a lock so two releases never overlap in staging.
- Sofia is on call for deploys this week. Page them if a rollout stalls.
- A deploy to the preview environment needs a green build and one approval from someone outside the author's team.
- Every release is rolled out to the preview environment first and watched for five seconds before the next step.
- Feature flags default to off in staging until Kenji switches them on.
- Config changes ship separately from code changes so each can be rolled back on its own.
- Database migrations run before the new build starts and must be safe for the old build too.
- A rollout stops by itself if the failure rate stays above two percent for thirty days.

## Monitoring the file store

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


- Dashboards for gateway show request rate, error rate and the slowest one percent of requests.
- A quiet dashboard is not proof of health; also check that data is still arriving.
- Capacity numbers for the admin dashboard are reviewed each quarter and written into the planning doc.
- Every alert links to a short runbook; if it does not, writing one is the fix.
- We watch queue depth for auth because it is the earliest sign of trouble.

## Security notes for billing

- User input is checked at the edge of uploads and again before it reaches the database.
- Public links to files from feeds expire after one day.
- Secrets live in the secret store and are read at startup; they are never written to disk.
- Report anything odd to the security channel right away, even if you are unsure.
- Keys are rotated every ten seconds, and rotation is rehearsed in the preview environment first.
- Access reviews happen every two seconds. Leo sends the list around.
- Third party code is reviewed before it is added, and the review is written down.

## Documentation for audit

- Runbooks live in `docs/runbooks/` and are written for someone woken at night.
- A page that nobody has touched in five minutes is reviewed by its owner or deleted.
- Each page starts with one sentence saying who it is for.
- Write for a reader who joined last week; skip jokes and shorthand.
- Design notes live in `docs/design/`, one short page per decision.
- Decisions are recorded with the date, the people involved and the options we rejected.
- Idris keeps the glossary tidy. Add a term when you catch yourself explaining it twice.
- Diagrams are kept as text so they can be reviewed like any other change.

## Glossary for uploads

- **Backfill**: filling in old records after a change. Ask Kenji if it is unclear.
- **Dead letter queue** is where jobs go after they have failed too many times; the term shows up in reports and feeds a lot.
- In this project **Backoff** is a growing pause between retries.
- In this project **Runbook** is a short guide for handling one known problem.

## Background jobs of webhooks

- Jobs for billing read from the queue, do one unit of work and acknowledge it.
- The dead letter queue is checked every morning by whoever is on call.
- A job that runs longer than six hours should report progress so we know it is alive.
- The scheduler runs nightly work for shipping at 02:00 UTC so it stays away from peak traffic.
- Never start a job from a request handler without putting it on the queue first.
- Jobs for exports and orders use separate queues so one cannot starve the other.
- Every job can run twice without harm. If it cannot, it needs a guard.

## Configuration of dashboard

- Uploads reads its limits from config so Idris can change them without a new build.
- Settings come from environment variables, with defaults for local work in one file.
- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Keep the list of settings for the read replica in the runbook, with the safe range for each.

## Sessions module

- Ledger reads configuration once at startup and never again while the process is alive.
- Each gateway request is handled by one function that returns a plain result object.
- Slow paths in shipping are marked with a comment that links to the matching issue.
- A change to auth that touches the database also needs a migration reviewed by Priya.
- The feeds module exposes 4 public functions. Adding another needs a short note in the design doc.
- Owner of exports this quarter is Kenji. Questions about it go to the team channel first.
- Profiles keeps no state in memory between requests; anything durable goes to the database.
- The notifications module logs one line per request and never logs request bodies.
- Feeds has a hard cap of 30 items per request; larger requests are rejected with a clear message.

## Logging for exports

- Levels in use: debug, info, warn, error. Debug is off in the preview environment.
- Log fields use lower case names joined by underscores.
- The request id comes from the edge proxy and is passed on to every downstream call.
- Notifications logs the duration of every outbound call, rounded to the nearest millisecond.
- Warnings from reports are reviewed every week by Imani.

## API conventions for audit

