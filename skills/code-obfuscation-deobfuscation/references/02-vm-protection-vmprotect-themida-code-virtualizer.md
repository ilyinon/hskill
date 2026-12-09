# code-obfuscation-deobfuscation technical reference

For other original section numbers, use the [entry index](../SKILL.md#references).

## 5. VM PROTECTION (VMProtect / Themida / Code Virtualizer)

### 5.1 VM Architecture

Look for a separate virtual instruction stream and state. The usual loop fetches a bytecode instruction, decodes it, runs a handler, and updates the virtual instruction pointer.

### 5.2 VM Entry Point Identification

Register saves can be clues. On 32-bit x86, a prologue with `pushad` and `pushfd` gains meaning only when the subsequent code initializes virtual state and starts fetching bytecode.

### 5.3 Handler Table Extraction

```
1. Find dispatcher (large switch or indirect jump via table)
2. Each case/entry = one VM handler (implements one VM opcode)
3. Map handler addresses to operations by analyzing each handler:
   - Handler reads operand from bytecode stream (esi)
   - Performs operation on VM registers/stack
   - Advances bytecode pointer
   - Returns to dispatcher
```

### 5.4 Devirtualization Approaches

| Method | Description | Tool |
|---|---|---|
| Manual handler mapping | Reverse each handler, build ISA spec | IDA + scripting |
| Supplied trace | Map observed handler executions and record coverage | REVEN, Pin |
| Symbolic lifting | Symbolically execute handlers, lift to IR | Triton, miasm |
| Pattern matching | Match handler patterns to known VM families | Custom scripts |

### 5.5 VMProtect Specifics

- Uses opaque predicates in dispatcher
- Handler mutation: same opcode, different handler code per build
- Multiple VM layers (VM inside VM)
- Integrates anti-debug and integrity checks

---

## 6. STRING ENCRYPTION

### 6.1 Common Patterns

| Pattern | Example | Recovery |
|---|---|---|
| XOR loop | `for (i=0; i<len; i++) s[i] ^= key;` | Reconstruct the verified byte transform |
| Stack strings | Adjacent immediate stores | Reconstruct ordered writes on one path |
| RC4 encrypted | Encrypted blob + RC4 key in binary | Extract key, decrypt offline |
| AES encrypted | Encrypted blob + AES key derived at runtime | Trace key provenance statically or use supplied observations |
| Custom encoding | Base64 + XOR + reverse | Identify and verify each decoding step on inert bytes |

### 6.2 Recover a String from Verified Writes

In Ghidra, locate the routine at a verified entry with `getFunctionAt(address)`. If looking it up by name, `getGlobalFunctions(name)` yields candidates to disambiguate by address. Check references with `getReferencesTo(entry)` and verify the call site or stores in disassembly. [Ghidra API](https://ghidra.re/ghidra_docs/api/ghidra/program/flatapi/FlatProgramAPI.html)

For a little-endian stack string, replay only confirmed writes from one path in execution order. Missing bytes leave the requested range unresolved.

```python
def recover_stack_bytes(writes, start, length):
    memory = {}
    for offset, width, value in writes:
        raw = (value % (1 << (width * 8))).to_bytes(width, "little")
        memory.update((offset + i, byte) for i, byte in enumerate(raw))
    result = [memory.get(offset) for offset in range(start, start + length)]
    return bytes(result) if None not in result else None

writes = [(-4, 4, 0x00005858), (-4, 2, 0x4B4F)]
assert recover_stack_bytes(writes, -4, 3) == b"OK\x00"
assert recover_stack_bytes(writes, -5, 2) is None
```

---

## 7. IMPORT HIDING

In a PE, a sparse import table can reflect linkage or deferred resolution. Follow the indirect call back to its source. If a resolver hashes names, record the accumulator width, byte order, case normalization, seed, and module name handling. Match against available export names and retain collisions until the call site resolves them.

---

## 8. ANTI-DISASSEMBLY TRICKS

Compare the decompiler output with raw bytes at verified branch targets. Check instruction mode, branch guards, flags, stack effects, and exception handling before redefining code ranges. Put interpretation changes in analysis annotations and keep original bytes available for comparison. [Binary Analysis Patterns](https://github.com/wshobson/agents/blob/main/plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md#control-flow-patterns)

---

## 9. DECISION TREE

1. Preserve the original bytes. Identify file format, architecture or language, and the behavior or output in question. Start with static inspection for untrusted input.
2. Choose the smallest analysis supported by the evidence.

| Observation | First check |
|---|---|
| JavaScript source map, minified code, or module table | Check the [JavaScript branch](./javascript.md). |
| Raw legacy BIOS boot sector | Verify the sector layout and use the [16-bit reference](./16-bit-boot-sector.md). |
| Suspicious branch or unused computation | Compare instruction semantics and observable effects. See [opaque predicates](./01-junk-code-opaque-predicates.md#12-opaque-predicates). |
| Large switch or shared dispatcher | Track the selector and check compiler-generated switches. See [flattened control flow](./01-junk-code-opaque-predicates.md#3-control-flow-flattening-cff). |
| Separate bytecode stream and evolving virtual state | Map [the observed handlers](#53-handler-table-extraction) and their effects. |
| Repeated buffer writes, unreadable strings, or sparse imports | Follow the buffer or call target to its consumer. See [strings](#6-string-encryption) and [imports](#7-import-hiding). |
| Conflicting disassembly | Recheck raw bytes, instruction mode, and verified branch targets. |

3. If static evidence leaves a gap, evaluate the smallest relevant expression on inert data or compare against a supplied trace. Record the input range, the transformation or inference, and the check. Mark uncovered paths as unresolved. [Static analysis workflow](https://github.com/guelfoweb/malware-analysis-static/blob/main/SKILL.md#case-layout)
