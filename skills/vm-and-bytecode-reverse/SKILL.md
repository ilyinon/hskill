---
name: vm-and-bytecode-reverse
description: >-
  Custom VM and bytecode reverse engineering playbook. Use when CTF challenges
  or protected software implement custom virtual machines or WebAssembly
  modules with proprietary bytecode, dispatcher loops, or maze-style challenges.
---

# Vm And Bytecode Reverse

## Working approach

- Find the dispatcher and VM state rather than treating bytecode as native instructions
- Map opcode operands, widths, side effects, control flow, and I/O
- Extract the program and verify a small disassembler/emulator against native traces.

## Live service discipline

When the task supplies a server archive and a live endpoint, local reverse
engineering is a hypothesis, not a result. Spend at most 10 minutes or ~10 local
probes mapping the protocol, then make one harmless live connection and record
the response. A solver timeout after one retry closes the solver branch: inspect
protocol/session/resume edge cases or use the live baseline. Do not reconstruct
the whole PRNG or solver offline while the service is reachable.

If reversing identifies a PRNG/LCG and the goal is state or next-output
prediction, hand off to [symmetric-cipher-attacks](../symmetric-cipher-attacks/SKILL.md)
diagnostics and [lattice-crypto-attacks](../lattice-crypto-attacks/SKILL.md);
do not hand-roll repeated SMT or lattice encodings in the reversing branch.

## Evidence and limits

Reconstructed semantics explain the observed execution and recovered inputs work in the original program.

A guessed opcode map or solver result is insufficient; signedness, overflow, self-modifying bytecode, nested dispatch, and initialization can change behavior.

## Solving decisions

For unclear prerequisites or failed attempts, use [diagnostics](./references/diagnostics.md). Read the [worked case](./references/worked-cases.md) when a change of approach needs an example; recheck its assumptions.

## References

Choose the reference matching the current step; do not preload the catalog. Original section numbers are retained below. Select engine, version, and prerequisites before using examples; version/vendor tables are candidates to verify.

| Current need / original sections | Read selectively |
|---|---|
| 1. CUSTOM VM IDENTIFICATION; 2. ANALYSIS METHODOLOGY | [Read](./references/01-custom-vm-identification.md) |
| 3. COMMON VM PATTERNS IN CTF; 4. MAZE CHALLENGES; 5. REAL-WORLD VM PROTECTORS | [Read](./references/02-common-vm-patterns-in-ctf.md) |
| 6. TOOLS; 7. DECISION TREE; 8. CTF SOLVING WORKFLOW | [Read](./references/03-tools.md) |
