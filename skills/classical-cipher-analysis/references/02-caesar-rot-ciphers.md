# Caesar, Vigenère, and affine ciphers

For other sections, use the [entry index](../SKILL.md#references).

## 3. CAESAR / ROT CIPHERS

### 3.1 Brute Force

For an A–Z alphabet, retain all 26 shifts, including zero. English letter frequencies can rank them. For a short flag, prioritize the expected format, a crib, or an independent checksum.

```python
from collections import Counter
from string import ascii_letters, ascii_lowercase, ascii_uppercase

def chi_squared_score(text):
    expected = (8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.2, 0.8, 4.0, 2.4,
                6.7, 7.5, 1.9, 0.1, 6.0, 6.3, 9.1, 2.8, 1.0, 2.4, 0.2, 2.0, 0.1)
    counts = Counter(c.upper() for c in text if c in ascii_letters)
    total = sum(counts.values())
    if not total:
        return float("inf")
    return sum(
        (counts[letter] * 100 / total - p) ** 2 / p
        for letter, p in zip(ascii_uppercase, expected)
    )

def caesar_bruteforce(ciphertext):
    candidates = []
    for shift in range(26):
        offset = (26 - shift) % 26
        lower = ascii_lowercase[offset:] + ascii_lowercase[:offset]
        plaintext = ciphertext.translate(str.maketrans(ascii_letters, lower + lower.upper()))
        candidates.append((shift, chi_squared_score(plaintext), plaintext))
    return sorted(candidates, key=lambda candidate: candidate[1])
```

### 3.2 ROT13 and ROT47

```python
from codecs import decode

def rot13(text):
    return decode(text, "rot_13")

def rot47(text):
    return "".join(chr(33 + (ord(c) - 33 + 47) % 94) if "!" <= c <= "~" else c for c in text)
```

## 4. VIGENERE CIPHER

### 4.1 Full Attack Workflow

- With a known prefix or crib, derive candidate shifts by phase first (§4.4).
- With ciphertext only, rank periods using Kasiski and column IC. Compare leading periods with smaller divisors.
- Decrypt with each promising key and test the complete text against a crib, expected format, or other independent evidence. Record how punctuation and padding were handled.

### 4.2 IC-Based Key Length Detection

Pool the within-column coincidences and pair counts. Keep several candidate periods and treat short columns and multiples as weak evidence.

```python
from collections import Counter
from string import ascii_letters

def find_vigenere_key_length(ciphertext, max_key=20):
    letters = "".join(c.upper() for c in ciphertext if c in ascii_letters)
    ranked = []
    for period in range(1, min(max_key, len(letters) // 2) + 1):
        coincidences = pairs = 0
        for phase in range(period):
            column = letters[phase::period]
            pairs += len(column) * (len(column) - 1)
            coincidences += sum(n * (n - 1) for n in Counter(column).values())
        ranked.append((period, coincidences / pairs))
    return sorted(ranked, key=lambda candidate: candidate[1], reverse=True)
```

### 4.3 Per-Position Frequency Attack

For candidate period `m`, pass each normalized letter column `letters[i::m]` to `caesar_bruteforce`. Convert the shifts to key letters (0 = A). If the columns are short, retain several shifts per column and rank assembled keys by full-message evidence.

### 4.4 Known Plaintext

Derive each shift as `(cipher - plain) % 26`. Repeated positions in the candidate period must agree. A crib can determine part of a key, shown as `?`. Offsets count A–Z letters from zero, and punctuation passes through without advancing the key in this example. [Classical cipher cases](https://github.com/ljagiello/ctf-skills/blob/main/ctf-crypto/classic-ciphers.md#vigenere-cipher)

```python
from string import ascii_letters

def vigenere_crib(ciphertext, crib, period, offset=0):
    cipher = "".join(c.upper() for c in ciphertext if c in ascii_letters)
    plain = "".join(c.upper() for c in crib if c in ascii_letters)
    if period < 1 or offset < 0 or not plain or offset + len(plain) > len(cipher):
        return None

    key = ["?"] * period
    for i, p in enumerate(plain, start=offset):
        letter = chr(65 + (ord(cipher[i]) - ord(p)) % 26)
        phase = i % period
        if key[phase] not in ("?", letter):
            return None
        key[phase] = letter
    return "".join(key)

def vigenere_decrypt(ciphertext, key):
    if not key or any(c not in ascii_letters for c in key):
        raise ValueError("Use a complete A–Z key")
    shifts = [ord(c.upper()) - 65 for c in key]
    plaintext = []
    i = 0
    for c in ciphertext:
        if c in ascii_letters:
            base = ord("A" if c.isupper() else "a")
            c = chr(base + (ord(c) - base - shifts[i % len(shifts)]) % 26)
            i += 1
        plaintext.append(c)
    return "".join(plaintext)
```

## 5. AFFINE CIPHER

### 5.1 Definition

`E(x) = (a·x + b) mod 26` with `gcd(a, 26) = 1`.

### 5.2 Brute Force (312 combinations)

```python
from math import gcd
from string import ascii_letters, ascii_lowercase

def crack_affine(ciphertext):
    for a in range(1, 26):
        if gcd(a, 26) != 1:
            continue
        inverse = pow(a, -1, 26)
        for b in range(26):
            alphabet = "".join(ascii_lowercase[inverse * (x - b) % 26] for x in range(26))
            plaintext = ciphertext.translate(str.maketrans(ascii_letters, alphabet + alphabet.upper()))
            yield a, b, plaintext
```

### 5.3 Known Plaintext

Two pairs may leave several possible keys. Check every compatible key against more pairs or the full message.

```python
from math import gcd
from string import ascii_letters

def affine_from_known(plain1, cipher1, plain2, cipher2):
    letters = (plain1, cipher1, plain2, cipher2)
    if any(len(c) != 1 or c not in ascii_letters for c in letters):
        raise ValueError("Use single A–Z letters for the known pairs")
    p1, c1, p2, c2 = [ord(c.upper()) - 65 for c in letters]
    return [
        (a, (c1 - a * p1) % 26)
        for a in range(1, 26)
        if gcd(a, 26) == 1 and (a * (p2 - p1) - (c2 - c1)) % 26 == 0
    ]
```
