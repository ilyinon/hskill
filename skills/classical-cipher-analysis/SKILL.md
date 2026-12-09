---
name: classical-cipher-analysis
description: >-
  Classical cipher analysis playbook. Use when encountering substitution
  ciphers, Vigenere, transposition, XOR, or encoded text in CTF challenges
  that requires frequency analysis, Kasiski examination, or known-plaintext
  cryptanalysis. Also use for offline OpenSSL enc files with incomplete or
  misleading cipher hints.
---

# Classical Cipher Analysis

## Working approach

- Preserve the original representation and identify the alphabet, separators, and expected format.
- Start with the clue or known plaintext. Use the [decision tree](./references/04-decision-tree.md#10-decision-tree) to test competing encodings or cipher families and reclassify each decoded layer.
- For an offline `openssl enc` challenge, treat the named cipher as a hypothesis. Decode any Base64 wrapper, check for `Salted__`, then use the ciphertext length and repeated blocks to narrow the modes. Start passphrase tests with a small ready-made list such as John the Ripper's `password.lst`. If the hint fails, test common alternatives such as AES-CBC before expanding the password search. Check `-k` (passphrase) vs `-K` (raw key) and the plausible KDF/digest settings separately.
- Treat valid padding as a filter. Confirm the result with the expected flag syntax or a full file-format parse, then re-encrypt with the original parameters and compare the ciphertext. With OpenSSL 3, encryption with explicit `-S` emits only the ciphertext body. For a `Salted__` file, compare bodies or restore the original header and salt before comparing whole files.
- Verify the complete candidate against independent structure or known plaintext, then reproduce the ciphertext.

## Evidence and limits

A recovered key/transformation reproduces the ciphertext and yields independently plausible plaintext.

A readable fragment or matching frequency is not unique recovery; preserve alphabet conventions, padding, and multiple equivalent solutions.

## Solving decisions

For unclear prerequisites or failed attempts, use [diagnostics](./references/diagnostics.md). Read the [worked case](./references/worked-cases.md) when a change of approach needs an example; recheck its assumptions.

## References

Choose the reference matching the current step; do not preload the catalog. Original section numbers are retained below. Select engine, version, and prerequisites before using examples; version/vendor tables are candidates to verify.

| Current need / original sections | Read selectively |
|---|---|
| 1. CIPHER IDENTIFICATION METHODOLOGY; 2. MONOALPHABETIC SUBSTITUTION | [Read](./references/01-cipher-identification-methodology.md) |
| 3. CAESAR / ROT CIPHERS; 4. VIGENERE CIPHER; 5. AFFINE CIPHER | [Read](./references/02-caesar-rot-ciphers.md) |
| 6. HILL CIPHER; 7. TRANSPOSITION CIPHERS; 8. XOR CIPHER; 9. SPECIAL CIPHERS | [Read](./references/03-hill-cipher.md) |
| 10. DECISION TREE; 11. TOOLS | [Read](./references/04-decision-tree.md) |
