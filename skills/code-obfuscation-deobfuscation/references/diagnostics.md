# code-obfuscation-deobfuscation: decisions from evidence

Use the relevant row when choosing a technique or explaining a failed attempt.
Read only the branch supported by this task's evidence.

## Establish prerequisites

| Required fact | Smallest useful check |
|---|---|
| Observable semantics | Define input/output and reachable side effects that the simplified version must preserve. |
| Runtime compatibility | Check executable format, target OS, architecture, and linkage before choosing an isolated runtime. |
| Bit width and state | Record signedness, overflow, initialization and self-modifying/VM stages before folding predicates. |

## Distinguish the explanations

| Observation | Competing explanations | Next discriminating check |
|---|---|---|
| Recognizable prompt or status message | Input matching and output decoding may happen in separate routines | Trace string references and available symbols to the accepted input and the output transformation. Preserve exact input bytes, including punctuation. |
| Predicate looks algebraically constant | Mathematical integers or machine-width behavior | Evaluate it using the actual bit-vector contract. |
| Simplified output differs | Wrong predicate, missing state or bad emulator | Find the first divergence against the original trace. |

## Interpret failure and finish the task

A disassembler/emulator failure is not evidence that a branch is unreachable. Preserve the original and validate simplifications on independent inputs and side effects.

Track `original inputs/state -> exact machine semantics -> simplified representation -> matching outputs/effects`. Mark each edge proved or unknown and stop at the requested
result. A synthetic contract or supplied trace supports only its stated model;
production behavior needs independent evidence from the actual implementation.

## Validate an offline simplification

Simplify one expression or block at a time and keep the original alongside it. Use boundary values for signedness, overflow, and shifts. Compare changes to state or output as well as the final returned value. If the sample is untrusted, perform static analysis or evaluate a small isolated expression model rather than running the original file.
