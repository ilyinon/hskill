# classical-cipher-analysis technical reference

For other original section numbers, use the [entry index](../SKILL.md#references).

## 6. HILL CIPHER

Matrix-based cipher: `C = K · P mod 26` where K is an n×n key matrix.

### 6.1 Known-Plaintext Attack

Use aligned A–Z plaintext and ciphertext blocks as columns. Pick a plaintext block matrix with `gcd(det, 26) = 1`, compute `K = C · P⁻¹ mod 26`, then check every supplied block. The example handles 2×2 keys. For larger matrices use the same determinant check and a modular inverse.

```python
from itertools import combinations
from math import gcd
from string import ascii_letters

def crack_hill(known_plain, known_cipher):
    def values(text):
        return [ord(c.upper()) - 65 for c in text if c in ascii_letters]

    plain, cipher = values(known_plain), values(known_cipher)
    if len(plain) != len(cipher) or len(plain) % 2:
        return None
    pairs = list(zip(zip(plain[::2], plain[1::2]), zip(cipher[::2], cipher[1::2])))

    for ((a, b), c1), ((c, d), c2) in combinations(pairs, 2):
        det = a * d - b * c
        cipher_det = c1[0] * c2[1] - c1[1] * c2[0]
        if gcd(det, 26) != 1 or gcd(cipher_det, 26) != 1:
            continue
        inverse = pow(det, -1, 26)
        key = tuple(
            ((x * d - y * b) * inverse % 26, (y * a - x * c) * inverse % 26)
            for x, y in zip(c1, c2)
        )
        if all(tuple((u * p + v * q) % 26 for u, v in key) == block for (p, q), block in pairs):
            return key
    return None
```

If every available block selection is singular, use a longer crib or solve the congruences modulo 2 and modulo 13.

---

## 7. TRANSPOSITION CIPHERS

### 7.1 Rail Fence

```python
def rail_fence_decrypt(ciphertext, rails):
    """Decrypt rail fence cipher."""
    if rails < 1:
        raise ValueError("Use at least one rail")
    if rails == 1:
        return ciphertext
    n = len(ciphertext)
    # Build the zigzag pattern
    pattern = []
    for i in range(n):
        row = 0
        cycle = 2 * (rails - 1)
        pos = i % cycle
        row = pos if pos < rails else cycle - pos
        pattern.append((row, i))

    pattern.sort()

    # Fill in characters
    result = [''] * n
    ci = 0
    for _, orig_pos in pattern:
        result[orig_pos] = ciphertext[ci]
        ci += 1

    return ''.join(result)
```

Try rail counts from 2 up to a bound supported by the length and clue. Check the complete plaintext.

### 7.2 Columnar Transposition

```python
def columnar_decrypt(ciphertext, key):
    """Decrypt columnar transposition given key word."""
    if not key:
        raise ValueError("Use a non-empty column key")
    n_cols = len(key)
    n_rows = -(-len(ciphertext) // n_cols)  # ceiling division

    # Sort equal key letters by their original order.
    order = sorted(range(n_cols), key=lambda i: key[i])

    # Calculate column lengths (some may be shorter)
    full_cols = len(ciphertext) % n_cols
    if full_cols == 0:
        full_cols = n_cols

    # Split ciphertext into columns (in key order)
    columns = [''] * n_cols
    pos = 0
    for col_idx in order:
        col_len = n_rows if col_idx < full_cols else n_rows - 1
        columns[col_idx] = ciphertext[pos:pos + col_len]
        pos += col_len

    # Read off row by row
    plaintext = ''
    for row in range(n_rows):
        for col in range(n_cols):
            if row < len(columns[col]):
                plaintext += columns[col][row]

    return plaintext
```

---

### 7.3 Independent Row and Column Permutations

For a grid that preserves whole rows and columns, test permutations of each axis. A 5×5 grid has `5! × 5! = 14,400` candidates under this model. Use known positions or the expected format to filter them. [Grid permutation case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-crypto/classic-ciphers.md#grid-permutation-cipher-keyspace-reduction-bsidessf-2026)

## 8. XOR CIPHER

### 8.1 Single-Byte XOR

For a single key byte, test all 256 values on the original bytes and check candidates against the expected format or file parser.

### 8.2 Multi-Byte XOR (xortool)

```bash
xortool -m 40 ciphertext.bin             # rank periods up to 40
xortool -l 5 -c 20 ciphertext.bin        # period 5, expected most frequent byte 0x20
xortool -l 5 -b ciphertext.bin           # try all guesses for the most frequent byte
```

Match byte-frequency assumptions to the payload type. [xortool usage](https://github.com/hellman/xortool#usage)

### 8.3 Known Plaintext XOR

For a repeating key of period `m`, the fragment starts at phase `offset % m`. Check that recovered bytes agree wherever they occupy the same phase.

```python
def xor_known_plaintext(ciphertext, known_plain, offset=0):
    if offset < 0 or offset + len(known_plain) > len(ciphertext):
        return None
    return bytes(ciphertext[offset + i] ^ p for i, p in enumerate(known_plain))
```

### 8.4 Long XOR Periods in Raw Bytes

If the format or decoder suggests repeating XOR, look for repeated byte windows
in the suspected payload. Equal plaintext windows at the same key phase can
produce equal ciphertext windows. Keep the original byte offsets. Sample
several bounded regions that each span multiple plausible periods.

```python
from collections import Counter

def period_candidates(sample: bytes):
    width = 8
    last_seen = {}
    gaps = Counter()
    for offset in range(len(sample) - width + 1):
        window = sample[offset:offset + width]
        previous = last_seen.get(window)
        if previous is not None and offset - previous >= width:
            gaps[offset - previous] += 1
        last_seen[window] = offset
    return gaps.most_common(10)
```

Pass bounded samples of the original payload to `period_candidates`.

Treat frequent gaps as candidates. Repeated records can create the same
signal, and missing repeats can hide the fundamental period behind a multiple.
Check adjacent shifts and smaller divisors in another sample. Confirm the
period with the decoder's wraparound or independently known decoded structure.

---

## 9. SPECIAL CIPHERS

### 9.1 Bacon Cipher

Map the two styles to A/B and group by five. The historical alphabet shares I/J and U/V. The 26-letter variant uses separate codes. Try reversed polarity if the style mapping is uncertain.

```python
from string import ascii_letters, ascii_uppercase

def decode_bacon(text, historical=False, uppercase_is_b=True):
    alphabet = "ABCDEFGHIKLMNOPQRSTUWXYZ" if historical else ascii_uppercase
    bits = "".join("1" if c.isupper() == uppercase_is_b else "0" for c in text if c in ascii_letters)
    if len(bits) % 5:
        raise ValueError("Expected complete groups of five letters")
    values = (int(bits[i:i + 5], 2) for i in range(0, len(bits), 5))
    return "".join(alphabet[value] if value < len(alphabet) else "?" for value in values)
```

### 9.2 Polybius Square

```
    1 2 3 4 5
  ┌──────────
1 │ A B C D E
2 │ F G H I/J K
3 │ L M N O P
4 │ Q R S T U
5 │ V W X Y Z

"HELLO" = "23 15 31 31 34"
```

### 9.3 Playfair

Encrypt letter pairs in a keyed 5×5 grid. Merge I/J for this square and use the puzzle's filler convention to split repeated letters and pad an odd-length message. For decryption shift left or up and apply the same rectangle rule.

```
Key: "MONARCHY" → grid:
  M O N A R
  C H Y B D
  E F G I/J K
  L P Q S T
  U V W X Z

Rules:
  Same row → shift right, wrapping: MO → ON
  Same column → shift down, wrapping: ME → CL
  Rectangle → keep rows and swap columns: HE → CF
```

---

