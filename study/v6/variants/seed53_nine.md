# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is 60 engineers and one designer.
- Planning happens every second Tuesday; the backlog is kept short on purpose.
- Customers are mostly small shops with one to ten staff.
- Support questions about mailer are the most common ones we get.
- The product roadmap is reviewed every quarter with Leo from design.

## Background jobs of dashboard

- The dead letter queue is checked every morning by whoever is on call.
- Never start a job from a request handler without putting it on the queue first.
- The scheduler runs nightly work for inventory at 02:00 UTC so it stays away from peak traffic.
- Every job can run twice without harm. If it cannot, it needs a guard.
- Failed jobs retry 500 times with growing delays, then land in the dead letter queue.
- A job that runs longer than two seconds should report progress so we know it is alive.
- Jobs for scheduler read from the queue, do one unit of work and acknowledge it.
- Jobs for inventory and webhooks use separate queues so one cannot starve the other.

## API conventions for recommendations

- Money amounts are whole numbers in the smallest unit of the currency.
- All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.
- Breaking changes get a new version path; the old one stays for at least seven days after the announcement.
- Ids are opaque strings. Clients must not parse them.
- Every new endpoint is added to the shared API reference in the same change.

## Security notes for feeds

- Every service account has only the permissions billing needs and nothing more.
- Secrets live in the secret store and are read at startup; they are never written to disk.
- Third party code is reviewed before it is added, and the review is written down.
- Report anything odd to the security channel right away, even if you are unsure.
- Access reviews happen every fifteen minutes. Nora sends the list around.

## Configuration of profiles

- Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.
- Settings come from environment variables, with defaults for local work in one file.
- Do not read settings deep inside pricing; read them once and pass values down.
- Unknown settings stop the service at startup instead of being ignored.
- Every setting has a short comment saying what it does and what happens if it is missing.
- Changing a setting in the preview environment goes through the same review as a code change.
- Keep the list of settings for the cache layer in the runbook, with the safe range for each.

## Incident response for notifications

- The on-call person leads the incident until they hand over by name in the channel.
- Fix first, explain later. The review happens within one minute of the incident closing.
- Keep a running timeline in the incident doc while it is happening.
- A near miss gets a short review too, because it is cheap and teaches a lot.
- First minutes: say what is broken, who is looking, and when the next update comes.
- Each review ends with at most three actions, each with an owner and a date.
- Reviews are about the system, not about blaming Dana or anyone else.
- Updates go out every one day until the incident is closed, even if the update is 'no change'.

## Documentation for sessions

- A page that nobody has touched in fifteen minutes is reviewed by its owner or deleted.
- Diagrams are kept as text so they can be reviewed like any other change.
- Each page starts with one sentence saying who it is for.
- Runbooks live in `docs/runbooks/` and are written for someone woken at night.
- Decisions are recorded with the date, the people involved and the options we rejected.

## Logging for sessions

- Logs from the worker pool are kept for five seconds and then deleted.
- Log fields use lower case names joined by underscores.
- Never log passwords, tokens, card numbers or full email addresses.
- Do not log inside tight loops; log a summary after the loop instead.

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

- Error logs must include the module name, the request id and a short human readable cause.
- Stack traces go in a separate field so they do not break the one-line-per-event rule.
- Profiles logs the duration of every outbound call, rounded to the nearest millisecond.
- The request id comes from the edge proxy and is passed on to every downstream call.
- Logs are structured, one JSON object per line, with a request id on every line.
- Levels in use: debug, info, warn, error. Debug is off in staging.
- A log line that fires more than 3 times a minute should be sampled or removed.

## Glossary for inventory

- **Edge proxy**: the first server that receives public traffic. Ask Sofia if it is unclear.
- **Runbook** means a short guide for handling one known problem.
- **Cart**: the list of items a customer has picked but not yet paid for.
- **Ledger** is the append-only record of every money movement; the term shows up in exports and auth a lot.

## Deploys to production

- Feature flags default to off in the preview environment until Idris switches them on.
- Database migrations run before the new build starts and must be safe for the old build too.
- Config changes ship separately from code changes so each can be rolled back on its own.
- After each release, Sofia checks the dashboards for ten seconds and posts a short summary.
- Rolling back means redeploying the previous build; it takes about ten seconds.
- The release notes list every change to ledger and gateway in plain words.
- Every release is rolled out to the sandbox first and watched for one hour before the next step.

## Performance of search

- Batch work in groups of 15 so one slow item cannot stall the rest.
- Memory use of the edge proxy is checked after every release and compared with the previous one.
- Measure before changing anything. Paste the before and after numbers into the change description.
- Avoid fetching rows one at a time inside a loop; fetch them together.
- Do not tune by guesswork. Profile, change one thing, measure again.

## Monitoring the worker pool

- Capacity numbers for the api gateway are reviewed each quarter and written into the planning doc.
- Uptime checks hit staging every five seconds from three regions.
- Latency targets for imports are written next to the dashboard so everyone reads the same number.
- An alert fires when the scheduler stays above 20 percent of its limit for thirty days.
- Ravi reviews noisy alerts on the first Monday of each month and removes the useless ones.
- We watch queue depth for mailer because it is the earliest sign of trouble.
- Every alert links to a short runbook; if it does not, writing one is the fix.
- Dashboards for profiles show request rate, error rate and the slowest one percent of requests.

## Glossary for shipping

- In this project **Burn rate** is how fast we are using up our error budget.
- **Cold storage** is cheap, slow storage for old records; the term shows up in billing and returns a lot.
- **Fan-out**: sending one event to many consumers. Ask Marcus if it is unclear.
- **Edge proxy** is the first server that receives public traffic; the term shows up in checkout and recommendations a lot.

## Data retention for auth

- Large exports from checkout run as background jobs and are emailed as a download link.
- Do not copy production data to a laptop. Use the scrubbed sample set instead.
- Backups of the main database run every night and are kept for one hour.
- A restore drill happens once a quarter; Dana writes down how long it took.
- Deleting rows is done by marking them first; real deletion happens in a nightly job.
- Schema changes to imports are written so that the old and new builds can run side by side.

## Onboarding week 20

- Hana runs the Thursday walkthrough of the architecture. Bring questions.
- Ask questions in the team channel; nobody minds, and the answers help the next person.
- Pair with Imani on a small fix in returns to see how a change travels from idea to release.
- Shadow one incident review during your first month, even if you were not involved.
- Day one: get access to the shared drive, the chat workspace and the dashboards.
- Read the design notes for search and scheduler before your first on-call shadow shift.
- By the end of week one you should have shipped one small change to production.
- Your onboarding buddy is Idris. They will check in with you every seven days.

## Audit module

- Calls from exports to search go through a small interface so either side can be swapped out.
- Slow paths in feeds are marked with a comment that links to the matching issue.
