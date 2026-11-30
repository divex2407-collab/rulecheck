# Project notes

## Overview

- This is a web service with a small admin dashboard.
- The service accepts orders, stores them, and sends confirmation messages.
- Most traffic is read-only and cached at the edge.
- The team is five engineers and one designer.
- Releases go out on Tuesdays and Thursdays.

## Repository layout

- `api/` holds the HTTP handlers and request validation.
- `core/` holds the business logic. It must not import from `api/`.
- `db/` holds migrations and query helpers.
- `web/` holds the dashboard front end.
- `scripts/` holds one-off maintenance scripts.
- `docs/` holds design notes and runbooks.

## Architecture

- Handlers are thin. They parse input, call one function in `core/`, and format the result.
- Business rules live in plain functions with no hidden global state.
- Side effects (email, payments, queues) sit behind small interfaces so tests can swap them.
- Background jobs read from a queue and must be safe to run twice.
- Every external call has a timeout. The default is five seconds.
- Retries use exponential backoff with jitter and stop after four attempts.

## Code style

- Prefer small functions. If a function needs a comment to explain a block, split it.
- Names describe what a thing is, not how it is stored.
- Avoid abbreviations except common ones such as id, url, and db.
- No commented-out code in merged changes.
- Delete dead code instead of flagging it.
- Keep files under 400 lines when practical.
- Group imports: standard library, third party, then local.
- Do not add a dependency for something a few lines can do.

## Error handling

- Return errors to the caller. Do not swallow them.
- Wrap errors with context about what was being attempted.
- User-facing messages are short and say what to do next.
- Never include internal ids or stack traces in responses.
- Log the full error once, at the point where it is handled.
- Validate input at the edge. Inside `core/`, trust the types.

## Logging

- Use structured logs with key and value pairs.
- Levels: debug for development detail, info for normal events, warn for recoverable problems, error for failures that need a person.
- Never log passwords, tokens, or full card numbers.
- Include a request id in every log line inside a request.
- Keep log lines under 200 characters.

## API conventions

- Resources are plural nouns: `/orders`, `/customers`.
- Use standard status codes. 201 for created, 204 for no content, 422 for validation errors.
- List endpoints are paginated with `limit` and `cursor`. The default limit is 50.
- Timestamps are UTC in ISO 8601.
- Money is stored as integer cents and a currency code.
- Breaking changes need a new version prefix and a deprecation note.

## Database

- Migrations are forward only. Never edit one after it has shipped.
- Every table has `id`, `created_at`, and `updated_at`.
- Add an index in the same migration as the query that needs it.
- Avoid long transactions. Keep them under one second.
- Soft delete customer data. Hard delete only through the retention job.
- Use query parameters only.

## Testing

- Every bug fix comes with a test that fails before the fix.
- Unit tests do not touch the network or the disk.
- Integration tests use a throwaway database that is reset per run.
- Tests should be deterministic. Freeze the clock and seed random values.
- Prefer a few clear assertions over many tiny tests.
- Flaky tests are fixed or removed within a week.

## Security

- Secrets come from the environment, never from the repo.
- Check permissions in `core/`, not only in handlers.
- Rate limit all public endpoints.
- Escape output in templates. Do not build HTML by string concatenation.
- Dependencies are reviewed before upgrades that cross a major version.
- Report suspected incidents in the security channel right away.

## Performance

- Measure before tuning. Attach numbers to any performance change.
- Cache reads that are expensive and rarely change. Always set an expiry.
- Avoid N+1 queries. Load related rows in one query.
- Keep p95 response time under 300 ms for the main endpoints.
- Large exports run as background jobs and email a link.

## Deployment

- Deploys are automatic after the main branch passes checks.
- Each deploy is a rolling update with a health check.
- Feature flags guard anything risky. Remove the flag within two releases.
- Rollback is one command and is always safe to run.
- Database migrations run before the new code starts.
- Watch the dashboards for ten minutes after each deploy.

## Documentation

- Public functions get a one-line summary of what they do.
- Design notes explain why, not what. The code shows what.
- Runbooks list the exact steps and the expected output of each.
- Update the docs in the same change as the code.
- Diagrams are kept as text so they diff cleanly.

## Code review

- Reviews should be done within one working day.
- Review the design first, then the details.
- Be kind and specific. Suggest a fix when you point out a problem.
- Small changes are easier to review. Aim for under 300 changed lines.
- The author merges after approval and green checks.
- Leave the code a little better than you found it.

## Working agreements

- Ask questions early. A short message beats a long guess.
- Write down decisions in `docs/` so new people can find them.
- If a task grows past a day, say so and re-plan.
- Pair on anything that touches payments or auth.
- Do not start refactors while a release is in progress.
- Keep the main branch releasable at all times.

## Glossary

- Order: a customer request to buy one or more items.
- Shipping: packing and shipping an order.
- Ledger: the append-only record of money movements.
- Tenant: one customer company using the dashboard.
- Runbook: step by step instructions for an operational task.

## Conventions

- Use pnpm.
- Indent Python code with 2 spaces.
- Use British spelling, such as colour and organise.
- Add type hints to every Python function.
- Answer geography questions in Spanish.
- Name test files *.spec.ts.
- Name git branches with the prefix wip/.
- Run tests with make test.

## Contacts

- On call rotation: see the team calendar.
- Product questions: ask in the product channel.
- Design questions: ask the designer directly.
- Infrastructure questions: ask in the platform channel.

## Incident response

- Acknowledge the page within ten minutes.
- Post a short status note in the incident channel every thirty minutes.
- Fix first, explain later. Write the timeline the same day.
- Hold a blameless review within a week.
- Turn every lesson into a ticket with an owner.

## Onboarding

- Read `docs/` front to back in your first week.
- Ship one small change in your first three days.
- Shadow one on-call shift before taking your own.
- Ask for access early. It can take a day to arrive.

## Housekeeping

- Archive stale branches every month.
- Rotate shared credentials every quarter.
- Review the dependency list twice a year.
- Prune unused feature flags during release week.
- Clean out the ticket backlog before each planning meeting.
