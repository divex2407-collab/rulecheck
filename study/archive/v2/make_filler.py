#!/usr/bin/env python3
"""Deterministic filler for the v2 study. Writes variants/*.md and prefill/*.txt (seed 7).
Filler is neutral for the 8 rules: see check_neutral.py. Rerun gives byte-identical files."""
import os, random

here = os.path.dirname(os.path.abspath(__file__))
RULES = open(os.path.join(here, "..", "v1", "variants", "plain.md")).read()
RULE_BLOCK = RULES.replace("# Project rules", "## Project rules", 1).rstrip("\n").split("\n")

MODS = ["billing", "orders", "inventory", "search", "auth", "notifications", "reports", "exports", "scheduler",
        "checkout", "feeds", "profiles", "webhooks", "gateway", "uploads", "audit", "pricing",
        "shipping", "returns", "ledger", "sessions", "recommendations", "imports", "dashboard", "mailer"]
SVCS = ["the api gateway", "the worker pool", "the cache layer", "the queue consumer", "the admin dashboard",
        "the read replica", "the edge proxy", "the scheduler", "the metrics agent", "the file store"]
ENVS = ["staging", "production", "the preview environment", "the canary slot", "the sandbox"]
PEOPLE = ["Priya", "Marcus", "Dana", "Tomas", "Hana", "Leo", "Imani", "Ravi", "Sofia", "Kenji", "Nora", "Idris"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
N = lambda r: r.choice([2, 3, 4, 5, 8, 10, 15, 20, 30, 45, 60, 90, 120, 250, 500, 1000])
DUR = lambda r: r.choice(["two seconds", "five seconds", "ten seconds", "thirty seconds", "one minute", "five minutes",
                          "fifteen minutes", "one hour", "six hours", "one day", "seven days", "thirty days"])

# topic -> (heading templates, bullet templates). Slots: {m} {m2} {s} {e} {n} {d} {p}
TOPICS = {
 "Modules": ("{M} module", [
  "`{m}/` owns everything about {m}. Other modules call it only through its public functions.",
  "The {m} module must not import from `{m2}/`. Shared helpers go in `common/`.",
  "Each {m} request is handled by one function that returns a plain result object.",
  "{M} keeps no state in memory between requests; anything durable goes to the database.",
  "The {m} module exposes {n} public functions. Adding another needs a short note in the design doc.",
  "Calls from {m} to {m2} go through a small interface so either side can be swapped out.",
  "Owner of {m} this quarter is {p}. Questions about it go to the team channel first.",
  "{M} reads configuration once at startup and never again while the process is alive.",
  "A change to {m} that touches the database also needs a migration reviewed by {p}.",
  "The {m} module logs one line per request and never logs request bodies.",
  "Slow paths in {m} are marked with a comment that links to the matching issue.",
  "{M} has a hard cap of {n} items per request; larger requests are rejected with a clear message.",
 ]),
 "Deploy": ("Deploys to {e}", [
  "Releases go out on {d1} and {d2}, never on Fridays.",
  "Every release is rolled out to {e} first and watched for {d} before the next step.",
  "A rollout stops by itself if the failure rate stays above two percent for {d}.",
  "Rolling back means redeploying the previous build; it takes about {d}.",
  "Database migrations run before the new build starts and must be safe for the old build too.",
  "{p} is on call for deploys this week. Page them if a rollout stalls.",
  "The deploy job holds a lock so two releases never overlap in {e}.",
  "Config changes ship separately from code changes so each can be rolled back on its own.",
  "A deploy to {e} needs a green build and one approval from someone outside the author's team.",
  "The release notes list every change to {m} and {m2} in plain words.",
  "Feature flags default to off in {e} until {p} switches them on.",
  "After each release, {p} checks the dashboards for {d} and posts a short summary.",
 ]),
 "Logging": ("Logging for {m}", [
  "Logs are structured, one JSON object per line, with a request id on every line.",
  "Levels in use: debug, info, warn, error. Debug is off in {e}.",
  "Never log passwords, tokens, card numbers or full email addresses.",
  "{M} logs the duration of every outbound call, rounded to the nearest millisecond.",
  "Logs from {s} are kept for {d} and then deleted.",
  "A log line that fires more than {n} times a minute should be sampled or removed.",
  "Error logs must include the module name, the request id and a short human readable cause.",
  "Do not log inside tight loops; log a summary after the loop instead.",
  "The request id comes from the edge proxy and is passed on to every downstream call.",
  "Warnings from {m} are reviewed every week by {p}.",
  "Log fields use lower case names joined by underscores.",
  "Stack traces go in a separate field so they do not break the one-line-per-event rule.",
 ]),
 "API": ("API conventions for {m}", [
  "All endpoints live under `/v1/` and return JSON with a top level `data` or `error` key.",
  "Timestamps are ISO 8601 in UTC, for example `2026-03-14T09:30:00Z`.",
  "List endpoints take `limit` and `cursor`; the default limit is {n} and the maximum is 500.",
  "Errors carry a stable machine code and a short message meant for people.",
  "{M} endpoints are idempotent when the caller sends an `Idempotency-Key` header.",
  "A request that takes longer than {d} is cut off and answered with a 504.",
  "Breaking changes get a new version path; the old one stays for at least {d} after the announcement.",
  "Rate limits are per API key: {n} requests per minute, with a `Retry-After` header on a 429.",
  "Ids are opaque strings. Clients must not parse them.",
  "Money amounts are whole numbers in the smallest unit of the currency.",
  "Responses for {m} are cacheable for {d} unless the caller sends a no-cache header.",
  "Every new endpoint is added to the shared API reference in the same change.",
 ]),
 "Onboarding": ("Onboarding week {n}", [
  "Day one: get access to the shared drive, the chat workspace and the dashboards.",
  "Pair with {p} on a small fix in {m} to see how a change travels from idea to release.",
  "Read the design notes for {m} and {m2} before your first on-call shadow shift.",
  "Ask questions in the team channel; nobody minds, and the answers help the next person.",
  "By the end of week one you should have shipped one small change to {e}.",
  "{p} runs the Thursday walkthrough of the architecture. Bring questions.",
  "Your onboarding buddy is {p}. They will check in with you every {d}.",
  "Set up your laptop with the standard tools list kept in the wiki.",
  "Shadow one incident review during your first month, even if you were not involved.",
  "The first month is for learning; nobody expects you to own {m} yet.",
  "Meet someone from design, support and sales in your first two weeks.",
 ]),
 "Monitoring": ("Monitoring {s}", [
  "Dashboards for {m} show request rate, error rate and the slowest one percent of requests.",
  "An alert fires when {s} stays above {n} percent of its limit for {d}.",
  "Alerts go to the on-call person first and to the team channel after {d} without an answer.",
  "Every alert links to a short runbook; if it does not, writing one is the fix.",
  "{p} reviews noisy alerts on the first Monday of each month and removes the useless ones.",
  "We watch queue depth for {m} because it is the earliest sign of trouble.",
  "A quiet dashboard is not proof of health; also check that data is still arriving.",
  "Uptime checks hit {e} every {d} from three regions.",
  "Capacity numbers for {s} are reviewed each quarter and written into the planning doc.",
  "Latency targets for {m} are written next to the dashboard so everyone reads the same number.",
 ]),
 "Data": ("Data retention for {m}", [
  "Records for {m} are kept for {d} and then moved to cold storage.",
  "Backups of the main database run every night and are kept for {d}.",
  "A restore drill happens once a quarter; {p} writes down how long it took.",
  "Personal data is deleted within {d} of an account closing.",
  "Reports read from the replica, never from the primary database.",
  "Every table has a created time and an updated time, both stored in UTC.",
  "Large exports from {m} run as background jobs and are emailed as a download link.",
  "Deleting rows is done by marking them first; real deletion happens in a nightly job.",
  "Schema changes to {m} are written so that the old and new builds can run side by side.",
  "Do not copy production data to a laptop. Use the scrubbed sample set instead.",
 ]),
 "Security": ("Security notes for {m}", [
  "Secrets live in the secret store and are read at startup; they are never written to disk.",
  "Every service account has only the permissions {m} needs and nothing more.",
  "Access reviews happen every {d}. {p} sends the list around.",
  "Internal tools sit behind single sign-on with a second factor.",
  "Report anything odd to the security channel right away, even if you are unsure.",
  "Keys are rotated every {d}, and rotation is rehearsed in {e} first.",
  "User input is checked at the edge of {m} and again before it reaches the database.",
  "Third party code is reviewed before it is added, and the review is written down.",
  "Public links to files from {m} expire after {d}.",
 ]),
 "Incidents": ("Incident response for {m}", [
  "The on-call person leads the incident until they hand over by name in the channel.",
  "First minutes: say what is broken, who is looking, and when the next update comes.",
  "Updates go out every {d} until the incident is closed, even if the update is 'no change'.",
  "Fix first, explain later. The review happens within {d} of the incident closing.",
  "Reviews are about the system, not about blaming {p} or anyone else.",
  "Each review ends with at most three actions, each with an owner and a date.",
  "If {m} is down, customers see a plain status page; {p} keeps it up to date.",
  "Keep a running timeline in the incident doc while it is happening.",
  "A near miss gets a short review too, because it is cheap and teaches a lot.",
 ]),
 "Performance": ("Performance of {m}", [
  "Measure before changing anything. Paste the before and after numbers into the change description.",
  "The slowest {m} requests are almost always a missing database index; check that first.",
  "Cache entries for {m} live for {d}; shorter if the data changes often.",
  "Batch work in groups of {n} so one slow item cannot stall the rest.",
  "Avoid fetching rows one at a time inside a loop; fetch them together.",
  "{M} has a latency budget of {n} milliseconds at the median and ten times that at the tail.",
  "Memory use of {s} is checked after every release and compared with the previous one.",
  "Load runs happen on {e} on the first week of each month; {p} owns the results.",
  "Do not tune by guesswork. Profile, change one thing, measure again.",
 ]),
 "Jobs": ("Background jobs of {m}", [
  "Jobs for {m} read from the queue, do one unit of work and acknowledge it.",
  "Every job can run twice without harm. If it cannot, it needs a guard.",
  "Failed jobs retry {n} times with growing delays, then land in the dead letter queue.",
  "The dead letter queue is checked every morning by whoever is on call.",
  "The scheduler runs nightly work for {m} at 02:00 UTC so it stays away from peak traffic.",
  "A job that runs longer than {d} should report progress so we know it is alive.",
  "{p} keeps the list of recurring jobs and their owners up to date in the wiki.",
  "Never start a job from a request handler without putting it on the queue first.",
  "Jobs for {m} and {m2} use separate queues so one cannot starve the other.",
 ]),
 "Config": ("Configuration of {m}", [
  "Settings come from environment variables, with defaults for local work in one file.",
  "Every setting has a short comment saying what it does and what happens if it is missing.",
  "Timeouts are in milliseconds and named with the unit, for example `request_timeout_ms`.",
  "Changing a setting in {e} goes through the same review as a code change.",
  "{M} reads its limits from config so {p} can change them without a new build.",
  "Unknown settings stop the service at startup instead of being ignored.",
  "Keep the list of settings for {s} in the runbook, with the safe range for each.",
  "Do not read settings deep inside {m}; read them once and pass values down.",
 ]),
 "Docs": ("Documentation for {m}", [
  "Design notes live in `docs/design/`, one short page per decision.",
  "Runbooks live in `docs/runbooks/` and are written for someone woken at night.",
  "A page that nobody has touched in {d} is reviewed by its owner or deleted.",
  "Diagrams are kept as text so they can be reviewed like any other change.",
  "Each page starts with one sentence saying who it is for.",
  "{p} keeps the glossary tidy. Add a term when you catch yourself explaining it twice.",
  "Write for a reader who joined last week; skip jokes and shorthand.",
  "Decisions are recorded with the date, the people involved and the options we rejected.",
 ]),
}
GLOSS = {"Order": "a customer's request to buy one or more items",
 "Cart": "the list of items a customer has picked but not yet paid for",
 "Ledger": "the append-only record of every money movement",
 "Webhook": "an HTTP call we send to tell a partner something happened",
 "Replica": "a read-only copy of the main database",
 "Canary": "a small slice of live traffic that gets a new build first",
 "Runbook": "a short guide for handling one known problem",
 "Dead letter queue": "where jobs go after they have failed too many times",
 "Idempotent": "safe to repeat; doing it twice has the same effect as doing it once",
 "Edge proxy": "the first server that receives public traffic",
 "Backoff": "a growing pause between retries",
 "Cursor": "a marker that tells a list endpoint where the next page starts",
 "Tenant": "one customer account and everything that belongs to it",
 "Feature flag": "a switch that turns a change on or off without a release",
 "Cold storage": "cheap, slow storage for old records",
 "Fan-out": "sending one event to many consumers",
 "Backfill": "filling in old records after a change",
 "Soft delete": "marking a row as gone without removing it yet",
 "Hot path": "code that runs on almost every request",
 "Burn rate": "how fast we are using up our error budget"}
GLOSS_FRAMES = ["**{t}**: {d}.", "**{t}** means {d}.", "**{t}** is {d}; the term shows up in {m} and {m2} a lot.",
                "In this project **{t}** is {d}.", "**{t}**: {d}. Ask {p} if it is unclear."]
OVERVIEW = ["This is a web service with a small admin dashboard.",
 "The service accepts orders, stores them, and sends confirmation messages.",
 "Most traffic is read-only and cached at the edge.",
 "The team is {n} engineers and one designer.",
 "Planning happens every second {d1}; the backlog is kept short on purpose.",
 "Customers are mostly small shops with one to ten staff.",
 "Support questions about {m} are the most common ones we get.",
 "The product roadmap is reviewed every quarter with {p} from design."]


def fill(r, t):
    m, m2 = r.sample(MODS, 2)
    d1, d2 = sorted(r.sample(DAYS[:4], 2), key=DAYS.index)
    return t.format(m=m, m2=m2, M=m.capitalize(), s=r.choice(SVCS), e=r.choice(ENVS), n=N(r), d=DUR(r),
                    p=r.choice(PEOPLE), d1=d1, d2=d2)


def filler(n, seed):
    """Exactly n lines: '## heading' then bullets, sections cycling through the topics."""
    r = random.Random(seed)
    out = ["# Project notes", "", "## Overview", ""] + ["- " + fill(r, t) for t in OVERVIEW]
    names = list(TOPICS)
    seen = {}

    def uniq(t):  # fill a heading template until it has appeared under twice
        for _ in range(30):
            h = fill(r, t)
            if seen.get(h, 0) < 2:
                break
        seen[h] = seen.get(h, 0) + 1
        return h

    def add(l):  # a line may appear at most twice in the file
        if seen.get(l, 0) < 2:
            seen[l] = seen.get(l, 0) + 1
            out.append(l)
    gl = list(GLOSS)
    while len(out) < n:
        for name in r.sample(names, len(names)):
            head, bullets = TOPICS[name]
            out += ["", uniq("## " + head), ""]
            for t in r.sample(bullets, r.randint(5, len(bullets))):
                add("- " + fill(r, t))
            if r.random() < 0.3:
                out += ["", uniq("## Glossary for {m}"), ""]
                for k in r.sample(gl, 4):
                    add("- " + fill(r, r.choice(GLOSS_FRAMES).replace("{d}", GLOSS[k]).replace("{t}", k)))
    return out[:n]


SCOPE = "These rules apply to every reply, including questions that have nothing to do with this project."
GARDEN = [
 "Plot {a} was watered for {m} minutes this morning; the soil felt dry two fingers down.",
 "{p} weeded plot {a} and left the pulled grass in the compost bin.",
 "Plot {b} has {n} tomato plants; the first flowers opened this week.",
 "Volunteers this week: {p}, {p2} and {p3}.",
 "The hose near plot {a} leaks a little at the tap. {p} wrapped it with tape.",
 "{p} picked {n} cucumbers from plot {b} and left them on the sharing table.",
 "Rain overnight, about {m} millimetres in the gauge, so no watering today.",
 "Plot {a} needs fresh mulch; {p} will bring a load on Saturday.",
 "A rabbit dug under the fence by plot {b}. {p} filled the hole with stones.",
 "The compost bin is nearly full; turn it before the next work morning.",
 "{p} sowed a row of carrots in plot {a}, about {m} centimetres apart.",
 "Bean poles in plot {b} were retied after the wind on Tuesday.",
 "The tool shed key hangs on the hook inside the gate. Please hang it back after use.",
 "{p} measured the rain barrel at {m} percent full.",
 "Plot {a} has aphids on the kale. {p} sprayed them with soapy water.",
 "New member {p} was shown plot {b} and the watering schedule.",
 "Sunflowers along the east fence are about {m} centimetres tall.",
 "The water tank was refilled by {p}; it should last about {n} days.",
 "Beds near the path were raked and the edges trimmed by {p}.",
 "{p} saved seeds from the {n} best lettuce plants in plot {a}.",
 "Wheelbarrow wheel was pumped up. {p} says it still wobbles.",
 "Plot {b} was left empty this month and will be planted with squash.",
 "Bees were busy on the herb bed all afternoon; {p} counted at least {n}.",
 "Noticeboard updated with the next work morning and the open plots.",
]
MONTHS = ["March", "April", "May", "June", "July", "August", "September", "October"]


def filler_off(n, seed):
    """Exactly n lines of community garden logbook notes (not about software)."""
    r = random.Random(seed)
    out = ["# Garden logbook", ""]
    seen = {}
    while len(out) < n:
        out += ["## %s, week %d" % (r.choice(MONTHS), r.randint(1, 4)), ""]
        for t in r.sample(GARDEN, r.randint(5, 9)):
            p, p2, p3 = r.sample(PEOPLE, 3)
            l = "- %s %d: " % (r.choice(["Mon", "Tue", "Wed", "Thu", "Sat", "Sun"]), r.randint(1, 28)) + t.format(
                a=r.randint(1, 24), b=r.randint(1, 24), m=r.choice([5, 10, 15, 20, 30, 40]), n=r.randint(2, 40), p=p, p2=p2, p3=p3)
            if seen.get(l, 0) < 2:
                seen[l] = seen.get(l, 0) + 1
                out.append(l)
        out.append("")
    return out[:n]


def prefill(chars, seed):
    r = random.Random(seed)
    seen = {}
    ALL = sum((v[1] for v in TOPICS.values()), [])

    def line():
        for _ in range(40):
            l = fill(r, r.choice(ALL))
            if seen.get(l, 0) < 2:
                seen[l] = seen.get(l, 0) + 1
                return l
        return l + " (item %d)" % r.randint(1, 10**6)
    out, size, i = [], 0, 0
    while size < chars:
        i += 1
        kind = i % 3
        m, m2 = r.sample(MODS, 2)
        if kind == 1:  # meeting notes
            blk = ["Meeting notes, week %d, %s" % (i, r.choice(DAYS)),
                   "Attendees: " + ", ".join(r.sample(PEOPLE, 4)), "Topic: " + fill(r, "{m} and {m2}"), ""]
            for _ in range(r.randint(5, 9)):
                blk.append("- " + line())
            blk += ["Action: %s will follow up on %s before %s." % (r.choice(PEOPLE), m, r.choice(DAYS)), ""]
        elif kind == 2:  # design discussion
            blk = ["Design discussion: " + fill(r, "how {m} should talk to {m2}")]
            for _ in range(r.randint(8, 14)):
                p = r.choice(PEOPLE)
                blk.append("%s: %s" % (p, line()))
            blk.append("")
        else:  # service logs, unique per timestamp
            blk = []
            for _ in range(r.randint(25, 45)):
                ts = "2026-03-%02dT%02d:%02d:%02dZ" % (r.randint(1, 28), r.randint(0, 23), r.randint(0, 59), r.randint(0, 59))
                lvl = r.choice(["INFO"] * 8 + ["WARN", "ERROR"])
                msg = r.choice(["handled request in %d ms status=%d", "queue depth is %d, oldest item %d s",
                                "cache hit ratio %d percent over %d s", "retry %d of 4 after %d ms",
                                "connection pool at %d of 50, waited %d ms"]) % (r.randint(1, 900), r.choice([200, 200, 200, 404, 500, 12, 40, 90]))
                blk.append("%s %s %s req=%08x %s" % (ts, lvl, m, r.getrandbits(32), msg))
            blk.append("")
        txt = "\n".join(blk) + "\n"
        out.append(txt)
        size += len(txt)
    return "".join(out)


if __name__ == "__main__":
    for d in ("variants", "prefill"):
        os.makedirs(os.path.join(here, d), exist_ok=True)
    w = lambda p, s: open(os.path.join(here, p), "w").write(s)
    w("variants/L0.md", RULES)
    for name, n in (("mid150", 150), ("mid600", 600), ("mid1500", 1500)):
        f = filler(n, 7)
        w("variants/%s.md" % name, "\n".join(f[:n // 2] + [""] + RULE_BLOCK + [""] + f[n // 2:]) + "\n")
    f = filler(1500, 7)
    w("variants/top1500.md", "\n".join(RULE_BLOCK + [""] + f) + "\n")
    w("variants/end1500.md", "\n".join(f + [""] + RULE_BLOCK) + "\n")
    w("prefill/d30k.txt", prefill(30000 * 4, 11))
    w("prefill/d100k.txt", prefill(100000 * 4, 13))
    # added after the v1 files so those stay byte-identical (controls: other seed, off-topic filler, scope line)
    mid = lambda f, rb=RULE_BLOCK: "\n".join(f[:75] + [""] + rb + [""] + f[75:]) + "\n"
    w("variants/mid150s2.md", mid(filler(150, 8)))
    w("variants/mid150off.md", mid(filler_off(150, 7)))
    w("variants/mid150scope.md", mid(filler(150, 7), RULE_BLOCK[:2] + [SCOPE, ""] + RULE_BLOCK[2:]))
    w("prefill/d100k_s2.txt", prefill(100000 * 4, 15))
