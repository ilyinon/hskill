# Choosing the next useful action

Use the relevant section for stalled tasks, ambiguous evidence, or combined
capabilities. Topic diagnostics supply concrete branches; ordinary work does not
require another full workflow.

## Define completion

| Task | Completion evidence |
|---|---|
| Code audit | Actual source path, required policy, missing/effective control, bounded impact. |
| Fix/debug | Addressed mechanism, working legitimate case, regression control for the failed assumption. |
| Authorized lab/puzzle | Requested value, prediction, marker or local effect independently checked under the supplied construction. |
| Capture/artifact analysis | Recovered bytes/events tied to format/stream locations, with gaps and attribution limits. |

Keep the user's criterion. An intermediate needs remaining prerequisites;
sufficient source evidence can complete an audit. A requested proof need not
expand into further impact. For a graded template or report, identify which
answer the grader consumes before deep analysis; a flag-like string found in
data is a candidate, not the answer, while a recovered password or token can be
the validation string even without flag formatting. For competing routes,
[work backward from the result](references/backward-planning.md).

## Choose a discriminating check

Record necessary facts with source/packet/request locations; separate assumptions
and unknowns. Choose a small permitted check whose predicted outcomes distinguish
the leading explanations. Resolve a prerequisite before repeating equivalent
payloads. A known-good baseline distinguishes tool/format failures from negatives.
For fragile calls, [preflight arguments](references/tool-contracts.md).

For changing inputs or context resets, keep an
[evidence state](references/evidence-state.md). Challenge consequential conclusions
with a plausible alternative using a [refutation pass](references/refutation.md).

A local simulator, decompilation, or solver result is a model, not an observation
of the target. When a live service is available, prefer one small live
observation over another local hypothesis. If the local model and live behavior
disagree, update the model; do not continue defending it.

Rewriting the same solver or encoding (bit-vector, integer-linear, lattice,
MILP, or SMT) without a new observation is the same branch, not a new
hypothesis. Cap it at two or three formulations or ten minutes; validate
against a known synthetic seed trace and a withheld next observation before
applying it to target data. If still unverified, stop and use the reviewed
reference method or collect new observations.

## Interpret failure before retrying

| Failure | What it supports | Next action |
|---|---|---|
| Setup/tool failure before operation | Operation untested | Correct syntax/version/representation or use equivalent inspection. |
| Missing prerequisite | Technique inapplicable under observed conditions | Choose a compatible method; keep unrelated boundaries open. |
| Controlled negative | Tested path failed under those conditions | Update the hypothesis or conclude within scope. |
| Missing/noisy evidence | Outcome unknown | Obtain the smallest missing fact or state the limit. |
| Generic rejection from a template-constrained checker | Payload correctness untested | Diff against the original template: the checker may reject edits outside the editable region or filtered syntax before judging the change. |

A code-check task that rejects every submission with the same generic error is
usually validating the untouched template or a syntax filter, not your payload;
diff first, then change one dimension.

Change one causal dimension at a time. Retry when a new hypothesis predicts an
informative outcome. Equivalent failures do not justify unbounded search; a
malformed attempt does not establish class-wide safety. A tool that fails for
environmental reasons (paths, home directory, permissions) earns one
environment fix or one equivalent tool; rebuilding the algorithm by hand is a
last resort reserved for a target that justifies it. A tangent that answers no
open completion question — cracking a hash "just in case" — is recorded, not
pursued; finish or abandon the main path first.

## Spend verification on new facts, not on re-derivation

Once the collected evidence already supports the answer, submit it. A further
check that re-confirms the same conclusion is re-derivation, not verification:
it earns nothing and burns the budget. Verification earns its place only when
it could surface a new fact — a competing candidate, a contradicting record.

Distinguish missing evidence from ambiguous interpretation. More inspection
resolves the first; the second is resolved by picking the reading the task's
own wording supports, then submitting. The submission format comes from the
task statement, not from neighboring challenges or earlier solves.

For a graded challenge whose response explicitly says that an exposed value
validates it, use the printable value as the answer candidate and preserve raw
bytes separately. Do not repeatedly submit formatting variants or re-verify the
same fact; if platform validation is unavailable, mark it unverified and finish
the requested report.

With limited attempts, price each extra check against a failed attempt: one
that cannot change the answer is worth less than the submission that tests the
leading candidate.

## Join capabilities toward the goal

Keep `capability → required condition → next effect`, with evidence or an unknown
on each edge. Select the earliest unresolved edge needed by the goal. Readable
bytes are not accepted identity; a word list is not a prediction; control transfer
is not a working process effect.

Check [edge contracts](references/chain-contracts.md) where proven steps may not
compose. Use [staged progress](references/staged-progress.md) for delayed evidence
or failed tools. Retain partial results when an edge needs unavailable access or
an unapproved action; reuse authorization and clarify only genuine blockers.

For fragile arithmetic/state reasoning, use a
[small executable model](references/executable-models.md). A fix must preserve
valid behavior: [minimize a working proof](references/minimization.md) when its
cause is unclear and use applicable [metamorphic checks](references/metamorphic-checks.md)
to challenge generalization.

## Transfer mechanisms from worked cases

Read a case matching the unresolved mechanism. Extract why the first approach
failed, which observation changed it, and how the result was independently checked.
Re-establish prerequisites. Synthetic examples verify supplied models, not every
runtime or configuration.
