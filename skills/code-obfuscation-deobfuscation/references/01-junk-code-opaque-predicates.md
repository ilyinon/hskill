For other original section numbers, use the [entry index](../SKILL.md#references).


# SKILL: Code Obfuscation & Deobfuscation — Expert Analysis Playbook

> **AI LOAD INSTRUCTION**: Expert techniques for identifying, classifying, and defeating code obfuscation in native binaries. Covers junk code, opaque predicates, SMC, control flow flattening, movfuscator, VM protectors (VMProtect/Themida/Code Virtualizer), string encryption, import hiding, and anti-disassembly tricks. Base models often conflate packing with obfuscation and miss the distinction between static and dynamic deobfuscation strategies.

## 0. RELATED ROUTING

- [anti-debugging-techniques](../../anti-debugging-techniques/SKILL.md) when the obfuscated binary also has anti-debug layers
- [symbolic-execution-tools](../../symbolic-execution-tools/SKILL.md) when using angr/Z3 for automated deobfuscation
- [vm-and-bytecode-reverse](../../vm-and-bytecode-reverse/SKILL.md) for deep VM protector bytecode analysis

### Quick identification picks

| Observation | First check |
|---|---|
| Large switch or loop with many incoming edges | Trace the selector and where case blocks write it. Check for an ordinary compiler switch before attributing flattening. |
| Repeated `mov` instructions | Look for lookup tables and data-dependent selection before attributing movfuscation. |
| Buffer writes before execution or string use | Identify writes, bounds, and the buffer's consumer. |
| Sparse imports or unreadable strings | Check format, linkage, encodings, and references before concluding concealment. |

---

## 1. JUNK CODE & OPAQUE PREDICATES

### 1.1 Junk Code Insertion

Use def-use chains to identify instructions whose results are unused. Before removing a reachable instruction, check flags, memory writes, calls, exceptions, and whether later behavior depends on them.

### 1.2 Opaque Predicates

Fix width, signedness, and path constraints before simplification. For example, `x² ≥ 0` holds for mathematical integers. With a signed 32-bit wrapped product, `46341²` is `-2147479015`. A trace shows which path occurred on its inputs. A solver check can rule out the opposite condition under the stated model.

This Z3 example asks for an odd low bit in the 32-bit product of consecutive values. The result is `unsat`.

```sh
z3 -in <<'SMT'
(set-logic QF_BV)
(declare-const x (_ BitVec 32))
(assert (= ((_ extract 0 0) (bvmul x (bvadd x #x00000001))) #b1))
(check-sat)
SMT
```

[Eight-bit wraparound example](./worked-cases.md)

---

## 2. SELF-MODIFYING CODE (SMC)

Self-modifying code writes bytes that later become instructions. Follow the writes and the first transfer into the modified region. A string decoder can have the same loop shape, with a data consumer instead.

### 2.1 Recover bytes from a confirmed transform

Record the written range and reconstruct the smallest confirmed transform on inert bytes. Keep the result separate and inspect it as data.

```python
def xor_bytes(data, key):
    return bytes(value ^ key for value in data)

assert xor_bytes(bytes.fromhex("15 11"), 0x5A) == b"OK"
```

---

## 3. CONTROL FLOW FLATTENING (CFF)

### 3.1 Structure

Original sequential blocks are transformed into a dispatcher loop:

```
Original:      A → B → C → D

Flattened:     ┌──────────────────┐
               │   dispatcher     │
               │   switch(state)  │◄─────┐
               ├──────────────────┤      │
               │ case 1: block A  │──────┤
               │ case 2: block B  │──────┤
               │ case 3: block C  │──────┤
               │ case 4: block D  │──────┘
               └──────────────────┘
```

Each block sets `state = next_state` before jumping back to the dispatcher.

### 3.2 Recovery Techniques

Start within the candidate function. A shared dispatcher is supported by a selector feeding a branch or jump table and assignments to that selector in returning blocks. Record each transition with its guard and evidence. Normal switch tables and shared epilogues can also have many incoming edges. [Binary Analysis Patterns](https://github.com/wshobson/agents/blob/main/plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md#control-flow-patterns)

### 3.3 Summarize a Partial State Graph

Use recovered edges to organize the evidence. An empty successor list marks a confirmed terminal state. A state absent from the table remains unresolved.

```python
def summarize_states(entry, successors):
    pending = [entry]
    visited, unresolved = set(), set()
    while pending:
        state = pending.pop()
        if state in visited:
            continue
        visited.add(state)
        if state in successors:
            pending.extend(successors[state])
        else:
            unresolved.add(state)
    return visited, unresolved

edges = {0: (1, 2), 1: (3,), 3: (), 9: ()}
assert summarize_states(0, edges) == ({0, 1, 2, 3}, {2})
```

---

## 4. MOVFUSCATOR

### 4.1 Concept

All computation reduced to `mov` instructions only (Turing-complete via memory-mapped computation tables). Created by Christopher Domas.

### 4.2 Identification

- Function contains only `mov` instructions (no add, sub, xor, jmp, call)
- Large lookup tables in data section
- Memory-mapped flag registers

### 4.3 Demovfuscation

| Approach | Description |
|---|---|
| demovfuscator (tool) | Static analysis, recovers original operations from mov patterns |
| Supplied trace | Track input-dependent operations and record path coverage |
| Symbolic execution | Treat entire function as constraint system |

---

