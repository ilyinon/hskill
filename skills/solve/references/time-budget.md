# Do not spend the clock on waiting

Use whenever a plan involves sweeps, brute force, long jobs, or an unstable
service. Runs that take hours usually spent most of it waiting: on a scan whose
per-item cost was never measured, on minute-scale sleeps between polls, or on
re-scanning space the cache already covered. Waiting is not progress; price it,
cap it, or parallelize it before starting.

## Estimate the run

For a serial batch, bound the time spent on attempts and retry delays with
`items × ((1 + retries) × attempt_timeout + retries × max_retry_wait)`.
`retries` counts repeats after the first attempt. Allow separately for setup,
teardown, and any work outside those limits.

Run a small, representative pilot within the budget. Estimate elapsed time from
the measured throughput at the intended concurrency, including any retry
delays. Reduce the batch or change the approach if the estimate exceeds the
remaining budget.

Save completed results so a rerun can reuse them for the same inputs and
relevant settings. Record timeouts and transient failures separately. Leave
those items eligible for another attempt within the retry and time limits.

Before a long oracle extraction, price the whole job
(`items × probes_per_item × measured_time_per_probe`) and checkpoint each unit.
If the recovered value is a hash or other credential, first test whether it is
usable or crackable, or whether a write/auth pivot removes the need; do not
extract 40 characters only to discover no dictionary hits. Wait on the job's
session or a supervised log instead of polling a multi-minute job every 30
seconds.

## Reuse the connection and back off

For HTTP oracle sweeps, run one persistent client process with keep-alive and
parse responses in memory; never spawn a new `curl` and `grep` per probe. Keep
one in-flight probe unless measured target capacity permits more. On a timeout,
connection reset, 429, or 5xx, retry at most twice with exponential backoff
(0.5s, then 1s) and jitter. If latency triples or two consecutive requests
still fail after retries, stop the sweep, save progress, and reassess instead
of adding load.

## Access revoked or target down

Classify the failure before retrying. `Connection refused` or `no route to host`
means the service or port is down, not rate limiting; HTTP 429/503 or timeouts
suggest throttling. When a port refuses, one request to the base host or another
service port may return an explicit denial (for example "IP is not authorized"
or "authenticate first").

On an explicit authorization or access denial, stop retrying: no sleep loops,
background retry daemons, or proxy/alternate-IP variants. Record the exact
server message in `work/NOTES.md`, state the blocker, and stop instead of
searching public writeups or repositories for the solution. Do not search the
filesystem or environment for credentials or sessions unless the task supplies
or authorizes them. At most one bounded retry after a short pause is allowed for
an unexplained transient failure; a retry loop is not a wait.

## Wait for completion within a deadline

Run the job with an enforced wall-clock deadline and send progress to a log.
Use the job's session to wait for completion if the wait returns as soon as
the job finishes. If the tool only supports status polling, choose an interval
based on how soon you need to act and stop when the deadline is reached.

Check the final exit status before using the result summary. On a timeout or
failure, inspect the log and treat the run as incomplete. A background process
is not complete when the shell returns: use the tool's session/wait mechanism
or an explicit supervisor with a log and exit status; if it dies at shell exit,
rerun it as a waited/foreground job instead of assuming progress. A platform-provided
instance may need minutes of cold start after it reports running; price that
window before calling the service down ([ephemeral instances](ephemeral-instances.md)).

## Run independent jobs within the budget

Run independent jobs together when capacity allows. Keep a separate log for
each job. Set each deadline from the estimate plus a margin, within the
remaining task budget. If a dependency stays unavailable, cap the retries and
move on to work that can proceed.

## Know when to stop

Stop a job when its result can no longer change the next decision. If two
attempts yield no new information, change the approach before trying again.
Do not model untested outcomes indefinitely: when two consecutive reasoning or
tool cycles produce no new decision-changing fact, stop, write up to three
candidate paths, and run the cheapest discriminating check. These are hard
limits, not suggestions, and apply from `SKILL.md` without opening this
reference. Cap an exploratory serial sweep or oracle batch at five minutes or
100 requests per branch, whichever comes first: measure one request first,
prefer binary search over full enumeration, and at the cap record what remains
untested and switch approach or report the result. When one oracle is already
validated with controls and the target secret is proven useful (for example a
locally checked crackable hash), price the full extraction and run it as one
budgeted job (up to ten minutes or roughly 600 requests) with checkpoints
instead of abandoning it for crossing the exploratory cap.

For a CTF/lab branch, use a hard cap of three equivalent probes of one
primitive or five minutes without a new discriminating fact; then ask for a
title/hint or choose a different hypothesis instead of expanding the sweep.
A primitive is the mechanism, not one candidate name: three `404`s across
different paths mean stop that enumeration, and do not rerun it after a
context compaction. Record the dead end in `work/NOTES.md`.

Treat PRNG or token reverse engineering as one such branch: after two or three
standard constructions or five minutes without a new target observation, close
it and try another surface. A new seed, salt, or payload variant is not a new
hypothesis, and compaction does not reset the branch cap.

For a live-service lab, local reverse engineering is a bounded branch: after
10 minutes or ~10 local analysis calls without a new observation from the
service, make one minimal live request/connection or close the branch. Two
compactions on the same branch, or a solver timeout after one retry, are stop
signals. Compaction does not reset the gate.

Treat a state-recovery solver as one branch too: rewriting bit-vector,
integer-linear, lattice, MILP, or SMT encodings of the same unexplained state
without a new observation is not a new hypothesis. Cap it at two or three
formulations or ten minutes without a verified recovery on a known synthetic
seed trace, then use the reviewed reference method, collect more consecutive
observations from the same stream/session, or switch approach. Do not tune a
solver only on a synthetic trace when a live capture is available, and do not
discard the next observation at a capture boundary.

Cap writeup and RAG search like any job: one query per engine, one or two
engines, short timeouts; two generic-result searches for the same hypothesis
mean fall back to the supplied config and local analysis. Do not repeat the
search after compaction.
