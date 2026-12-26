# Keep evidence valid across changes and resumptions

For long runs, changed inputs, or handoffs, keep a short record in the task's
notes. Store necessary facts and links to originals. Redact sensitive values.
The conversation is the least durable storage in a run: write each finding —
candidate values, credentials, endpoints, ruled-out branches — into the record
when it appears, not at wrap-up. After a reset, reorientation is a read, not a
re-run of the analysis that produced it.

```text
goal: recover the requested bytes for r17 revision 5
sources:
  trace-a: capture.pcap, sha256 …, stream 3 packets 9–14, observed at t1
  config-a: supplied build-4.json, sha256 …, staging
claims:
  C1: frames contain r17 revision 4; observed; source trace-a
  C2: those frames satisfy current import; hypothesis; depends on C1, config-a
conditions: supplied member, tenant north, build 4; no current-build observation
open: consumer revision and issuer acceptance
next: inspect import manifest, then join contracts
completion: no requested value yet
```

A useful claim names its evidence location, conditions, status, and the claims it
depends on. Keep **observed fact**, **inference**, **hypothesis**, **contradicted**,
and **stale/needs recheck** distinct. Confidence words alone cannot replace a
missing dependency. Negative results also depend on the baseline, valid tool
operation, and tested conditions. Mark settled facts explicitly, including any
condition that would invalidate them, and record probes that mutate shared state
such as database rows or sessions. After compaction, do not re-test a settled
fact unless its condition changed. When a blocker's cause changes (for example
connection refused → explicit unauthorized IP), update the record before further
probes; stale blocker text causes more retries after compaction. Record each
active branch's attempt budget and closed branches with their evidence before a
long or compaction-prone step. For a live-service task, include the last live
observation and next live check in that record. Compaction is a reorientation,
not a new attempt budget; resume the recorded next check instead of reopening a
closed branch. If the notes remain unchanged while compactions occur, stop and
update them before continuing.

For a puzzle answer, record the artifact hash, task page, exact validator input,
input format (raw or wrapped), and verbatim verdict in the task's working
record. If the form advertises a raw nonce, preserve its width and leading zeros
and prefer the raw form for the first authorized normal check. When a reported
rejection lacks the exact input or page, keep acceptance unresolved and check
the submission format before changing a reproducible decode.

When an input changes, record a new source identity rather than overwriting the
old evidence. A file hash can identify bytes; it cannot prove the current live
configuration. Track the relevant build/session/object/time explicitly. Invalidate
only the claims whose required conditions or sources changed, then transitively
mark their dependants for recheck. Preserve still-valid historical observations.
If relevance is uncertain, mark that dependency unknown instead of silently
carrying the conclusion forward.

Example: a new build changes issuer validation. The captured token's issuer
remains an observed fact. The claim that the current consumer accepts that token,
and any impact inferred from acceptance, need a fresh check. An unrelated packet
length calculation does not become false because the build changed.

Before resuming after compaction or a handoff:

1. Recover the user's goal, scope, current result, earliest open dependency, and
   stop condition from the record.
2. Check source identities and the environment facts needed by that dependency.
   A missing artifact or unobserved environment is an explicit unknown.
3. Resume at the first affected edge. Reuse sound evidence instead of repeating
   every step or treating an old summary as a new observation.

Trace conclusions to raw artifacts. Support prior answers, captions, and
verification notes with independent evidence. Record missing observations as unknown.
