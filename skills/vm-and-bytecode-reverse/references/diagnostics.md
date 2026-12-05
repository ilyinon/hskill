# vm-and-bytecode-reverse: decisions from evidence

Use the relevant row when choosing a technique or explaining a failed attempt.
Read only the branch supported by this task's evidence.

## Establish prerequisites

| Required fact | Smallest useful check |
|---|---|
| Instruction grammar and VM state | Map opcode/operand lengths, widths, signedness, byte order and PC updates. |
| Observed semantics | Compare each small step with original supplied traces before solving the whole program. |

## Distinguish the explanations

| Observation | Competing explanations | Next discriminating check |
|---|---|---|
| Native disassembler gives nonsense | Custom bytecode or wrong native architecture | Identify the fetch/decode/dispatch loop and bytecode region. |
| Reversible stages depend on separate groups of puzzle inputs | Full enumeration or a smaller meet-in-the-middle search | Verify the inverse transitions at the actual bit width. Match intermediate states computed forward from the start and backward from the expected result, then check candidates against all constraints and the original program. |
| Emulator output differs | Operand decoding, PC width, initialization or side-effect error | Find the first divergent instruction, not just final output. |

## Interpret failure and finish the task

A solver candidate for an unverified emulator is not a recovered native input. Preserve widths and initialization; a tool decoding error is not evidence of obfuscation strength.

Track `bytecode bytes -> decoded instruction -> state transition -> matched trace -> recovered program/input result`. Mark each edge proved or unknown and stop at the requested
result. A synthetic contract or supplied trace supports only its stated model;
production behavior needs independent evidence from the actual implementation.

## Check a supplied VM trace

When the task provides a toy instruction stream or offline trace, compare state at the first mismatched step. Keep the instruction offset, raw bytes, decoded operand, and before-and-after state together. Check conditional branches on both taken and fall-through paths before relying on an emulator. Treat opcodes outside the supplied trace as unknown unless the decoder or a separate observation establishes them.
