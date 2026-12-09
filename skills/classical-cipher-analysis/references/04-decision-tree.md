# Classical cipher decision tree

For other sections, use the [entry index](../SKILL.md#references).

## 10. DECISION TREE

1. Preserve the original bytes, alphabet, and separators. Record any known text, format, or transformation clue.
2. For possible encodings, try a strict decoder and inspect the result. Reclassify a valid decoded layer as text, a structured file, or another ciphertext. Retain alternate hypotheses when evidence is weak. [Encoding checks](./01-cipher-identification-methodology.md#11-step-1-character-set-analysis)
3. Choose a candidate technique from the best evidence. Validate the complete output against an independent crib, checksum, or file parser, and reproduce the original ciphertext.

| Evidence | First check |
|---|---|
| Rotation, mirror, or linear letter clue | Enumerate [Caesar shifts](./02-caesar-rot-ciphers.md#31-brute-force), try [Atbash](./01-cipher-identification-methodology.md#23-atbash), or enumerate [affine keys](./02-caesar-rot-ciphers.md#52-brute-force-312-combinations). |
| Repeated word pattern or known letters | Test a [substitution crib](./01-cipher-identification-methodology.md#22-known-plaintext-crib-dragging) in both directions. |
| Periodic shifts or a keyword clue | Try a [Vigenère crib](./02-caesar-rot-ciphers.md#44-known-plaintext) or rank periods with Kasiski and column IC. |
| Original letter counts with scrambled order | Check [rail fence, columnar, or grid permutations](./03-hill-cipher.md#7-transposition-ciphers). |
| Two styles, pairs of coordinates, or digraphs | Check [Bacon, Polybius, or Playfair](./03-hill-cipher.md#9-special-ciphers). |
| Aligned blocks and a matrix clue | Recover the [Hill matrix](./03-hill-cipher.md#61-known-plaintext-attack). |
| Bytewise XOR clue, repeating byte structure, or expected file header | Test [XOR](./03-hill-cipher.md#8-xor-cipher) with the smallest supported key model. |

## 11. TOOLS

| Tool | Use |
|---|---|
| Python | Run the examples or test a custom alphabet and padding convention. |
| [CyberChef](https://github.com/gchq/CyberChef) | Inspect encoding layers with From Base64, From Hex, or From Morse Code. For Caesar, use ROT13 Brute Force and check shift zero separately. |
| [xortool](https://github.com/hellman/xortool#usage) | Analyze repeating XOR periods and test byte-frequency hypotheses. |
| [quipqiup](https://quipqiup.com) | Rank candidates for a monoalphabetic substitution puzzle. |
| [Ciphey](https://github.com/bee-san/Ciphey) | Automated solver: searches decoder chains (Base64/Hex/Morse, Caesar, Atbash, Vigenère with key recovery, rail fence) without knowing the cipher. Use `-r 'flag\{'` to accept only a crib match, `-d` to take the first plaintext candidate, `-f` for file input. Near-miss keys (Vigenère in particular) can pass its English check — still validate against known plaintext. Original Python 5.x remains on [PyPI](https://pypi.org/project/ciphey/). |
