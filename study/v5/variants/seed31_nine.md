# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 20 engineers and one designer.
- Planning happens every second Monday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about dashboard are the most common ones we get.
- The product roadmap is reviewed every quarter with Dana from design.

## Incident response for checkout

- A near miss gets a short review too, because it is cheap and teaches a lot.
- First minutes: say what is broken, who is looking, and when the next update comes.
- Updates go out every five minutes until the incident is closed, even if the update is 'no change'.
- The on-call person leads the incident until they hand over by name in the channel.
- Each review ends with at most three actions, each with an owner and a date.

## Performance of shipping

- Checkout has a latency budget of 5 milliseconds at the median and ten times that at the tail.
- Cache entries for reports live for thirty days; shorter if the data changes often.
- Load runs happen on staging on the first week of each month; Hana owns the results.
- Measure before changing anything. Paste the before and after numbers into the change description.
- Avoid fetching rows one at a time inside a loop; fetch them together.
- Memory use of the queue consumer is checked after every release and compared with the previous one.
- Batch work in groups of 1000 so one slow item cannot stall the rest.
- Do not tune by guesswork. Profile, change one thing, measure again.

## Documentation for webhooks

- Design notes live in `docs/design/`, one short page per decision.
- A page that nobody has touched in fifteen minutes is reviewed by its owner or deleted.
- Each page starts with one sentence saying who it is for.
- Diagrams are kept as text so they can be reviewed like any other change.
- Write for a reader who joined last week; skip jokes and shorthand.
- Marcus keeps the glossary tidy. Add a term when you catch yourself explaining it twice.

## Onboarding week 15

- Meet someone from design, support and sales in your first two weeks.
- Set up your laptop with the standard tools list kept in the wiki.
- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Your onboarding buddy is Dana. They will check in with you every five seconds.
- Ask questions in the team channel; nobody minds, and the answers help the next person.

## Deploys to the preview environment

- After each release, Sofia checks the dashboards for six hours and posts a short summary.
- The deploy job holds a lock so two releases never overlap in the sandbox.
- Config changes ship separately from code changes so each can be rolled back on its own.
- A rollout stops by itself if the failure rate stays above two percent for one hour.
- Releases go out on Tuesday and Wednesday, never on Fridays.
- A deploy to the canary slot needs a green build and one approval from someone outside the author's team.
- Database migrations run before the new build starts and must be safe for the old build too.

## Logging for notifications

- Error logs must include the module name, the request id and a short human readable cause.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.
- Logs from the api gateway are kept for thirty seconds and then deleted.
- The request id comes from the edge proxy and is passed on to every downstream call.
- Logs are structured, one JSON object per line, with a request id on every line.
- Never log passwords, tokens, card numbers or full email addresses.
- Shipping logs the duration of every outbound call, rounded to the nearest millisecond.
- Do not log inside tight loops; log a summary after the loop instead.
- Warnings from pricing are reviewed every week by Hana.
- A log line that fires more than 10 times a minute should be sampled or removed.

## Glossary for notifications

- In this project **Idempotent** is safe to repeat; doing it twice has the same effect as doing it once.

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

- In this project **Burn rate** is how fast we are using up our error budget.
- **Webhook**: an HTTP call we send to tell a partner something happened. Ask Marcus if it is unclear.
- **Order**: a customer's request to buy one or more items.

## Background jobs of search

- The dead letter queue is checked every morning by whoever is on call.
- Failed jobs retry 2 times with growing delays, then land in the dead letter queue.
- Never start a job from a request handler without putting it on the queue first.
- Jobs for returns read from the queue, do one unit of work and acknowledge it.
- Jobs for audit and feeds use separate queues so one cannot starve the other.
- A job that runs longer than thirty seconds should report progress so we know it is alive.
- The scheduler runs nightly work for audit at 02:00 UTC so it stays away from peak traffic.
- Leo keeps the list of recurring jobs and their owners up to date in the wiki.
- Every job can run twice without harm. If it cannot, it needs a guard.

## Imports module

- Calls from pricing to sessions go through a small interface so either side can be swapped out.
- A change to orders that touches the database also needs a migration reviewed by Imani.
- Owner of gateway this quarter is Kenji. Questions about it go to the team channel first.
- `dashboard/` owns everything about dashboard. Other modules call it only through its public functions.
- Returns keeps no state in memory between requests; anything durable goes to the database.
- Shipping reads configuration once at startup and never again while the process is alive.
- The scheduler module exposes 5 public functions. Adding another needs a short note in the design doc.
- Each shipping request is handled by one function that returns a plain result object.
- Slow paths in sessions are marked with a comment that links to the matching issue.

## Configuration of recommendations

- Unknown settings stop the service at startup instead of being ignored.
- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Keep the list of settings for the read replica in the runbook, with the safe range for each.
- Changing a setting in the preview environment goes through the same review as a code change.
- Settings come from environment variables, with defaults for local work in one file.
- Reports reads its limits from config so Tomas can change them without a new build.
- Do not read settings deep inside billing; read them once and pass values down.

## Security notes for mailer

- Internal tools sit behind single sign-on with a second factor.
- Third party code is reviewed before it is added, and the review is written down.
- Secrets live in the secret store and are read at startup; they are never written to disk.
- Public links to files from notifications expire after thirty seconds.
- Report anything odd to the security channel right away, even if you are unsure.
- Keys are rotated every two seconds, and rotation is rehearsed in the sandbox first.

## Glossary for reports

- **Fan-out**: sending one event to many consumers. Ask Imani if it is unclear.
- In this project **Tenant** is one customer account and everything that belongs to it.
- **Cursor** means a marker that tells a list endpoint where the next page starts.
- **Burn rate** is how fast we are using up our error budget; the term shows up in pricing and search a lot.

## API conventions for mailer

- Breaking changes get a new version path; the old one stays for at least ten seconds after the announcement.
- Money amounts are whole numbers in the smallest unit of the currency.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.
- Responses for billing are cacheable for five seconds unless the caller sends a no-cache header.
- Ids are opaque strings. Clients must not parse them.
- Errors carry a stable machine code and a short message meant for people.
- Scheduler endpoints are idempotent when the caller sends an `Idempotency-Key` header.
- List endpoints take `limit` and `cursor`; the default limit is 60 and the maximum is 500.
- A request that takes longer than five seconds is cut off and answered with a 504.

## Glossary for search

- **Order**: a customer's request to buy one or more items.
- **Feature flag** means a switch that turns a change on or off without a release.
- **Fan-out** is sending one event to many consumers; the term shows up in pricing and profiles a lot.
- **Webhook** is an HTTP call we send to tell a partner something happened; the term shows up in ledger and imports a lot.

## Monitoring the read replica
