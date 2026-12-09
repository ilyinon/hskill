# Cipher identification and substitution

For other sections, use the [entry index](../SKILL.md#references).

## 0. RELATED ROUTING

- [symmetric-cipher-attacks](../../symmetric-cipher-attacks/SKILL.md) for modern symmetric ciphers.
- [hash-attack-techniques](../../hash-attack-techniques/SKILL.md) for hash-based constructions.
- [lattice-crypto-attacks](../../lattice-crypto-attacks/SKILL.md) for knapsack-based ciphers.

## 1. CIPHER IDENTIFICATION METHODOLOGY

### 1.1 Step 1: Character Set Analysis

Record the original bytes and separators. A legal alphabet only makes an encoding possible. Try strict decoding, check the result for text, a known file structure, or another cipher, and keep the original hypothesis in play. Repeat this after each validated layer. [Crypto CTF Workflow](https://github.com/abelrguezr/hacktricks-skills/blob/main/skills/crypto/ctf-workflow/ctf-workflow/SKILL.MD#workflow-summary)

```python
from base64 import b64decode, b64encode
from string import ascii_letters, hexdigits

def analyze_charset(ciphertext):
    data = "".join(ciphertext.split())
    if not data:
        return []
    symbols = set(data)
    candidates = []
    if symbols <= set(ascii_letters):
        candidates.append("letters")
    if len(data) % 2 == 0 and symbols <= set(hexdigits):
        candidates.append("hex")
    if len(data) % 8 == 0 and symbols <= set("01"):
        candidates.append("byte-aligned binary")
    if symbols <= set(".-/"):
        candidates.append("Morse")
    if len(data) % 2 == 0 and symbols <= set("12345"):
        candidates.append("Polybius coordinates")

    padded = data if "=" in data else data + "=" * (-len(data) % 4)
    for name, alternate in (("Base64", None), ("Base64url", b"-_")):
        if alternate and symbols.isdisjoint("-_"):
            continue
        try:
            decoded = b64decode(padded, altchars=alternate, validate=True)
        except ValueError:
            continue
        if b64encode(decoded, altchars=alternate).decode("ascii") == padded:
            candidates.append(name)
    return candidates
```

### 1.2 Step 2: Frequency Analysis

Compare the distribution against the expected alphabet and language. Transposition preserves symbol counts, and simple substitution permutes those counts.

```python
from collections import Counter
from string import ascii_letters

def frequency_analysis(text):
    return Counter(c.upper() for c in text if c in ascii_letters)
```

### 1.3 Step 3: Index of Coincidence (IC)

For English A–Z text, IC around 0.065 is roughly language-like and 1/26 is the uniform baseline. Use IC as a clue for sufficiently long samples. Language, sample length, and grouping affect it. For digraph ciphers such as Playfair, inspect pair structure separately.

```python
from collections import Counter
from string import ascii_letters

def index_of_coincidence(text):
    counts = Counter(c.upper() for c in text if c in ascii_letters)
    length = sum(counts.values())
    if length < 2:
        return None
    return sum(n * (n - 1) for n in counts.values()) / (length * (length - 1))
```

### 1.4 Step 4: Kasiski Examination (for Polyalphabetic)

Vote on divisors of repeated groups' distances. Compare leading periods, divisors, and multiples with column IC and full-text checks. Chance repeats can vote for the wrong period.

```python
from collections import Counter
from string import ascii_letters

def kasiski(ciphertext, min_len=3, max_period=40):
    text = "".join(c.upper() for c in ciphertext if c in ascii_letters)
    last_seen = {}
    votes = Counter()
    for start in range(len(text) - min_len + 1):
        group = text[start:start + min_len]
        if group in last_seen:
            gap = start - last_seen[group]
            for period in range(2, min(gap, max_period) + 1):
                if gap % period == 0:
                    votes[period] += 1
        last_seen[group] = start
    return votes.most_common()
```

## 2. MONOALPHABETIC SUBSTITUTION

### 2.1 Frequency Analysis Attack

Use frequency order only to seed a key. Refine it with repeated-word patterns, cribs, or n-gram scores for the expected language. Preserve both directions of the mapping when filling in letters.

```python
from collections import Counter
from string import ascii_letters

def solve_substitution(ciphertext):
    english_order = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
    counts = Counter(c.upper() for c in ciphertext if c in ascii_letters)
    mapping = dict(zip((c for c, _ in counts.most_common()), english_order))
    translation = {**mapping, **{c.lower(): p.lower() for c, p in mapping.items()}}
    return ciphertext.translate(str.maketrans(translation)), mapping
```

### 2.2 Known Plaintext (Crib Dragging)

Try plausible alignments of the crib. Reject a placement when either side would map a letter to two different letters.

```python
from string import ascii_letters

def crib_drag_substitution(ciphertext, known_plain, known_cipher):
    if len(known_plain) != len(known_cipher) or not known_plain:
        return None

    mapping, reverse = {}, {}
    for plain, cipher in zip(known_plain, known_cipher):
        if plain not in ascii_letters or cipher not in ascii_letters:
            if plain != cipher:
                return None
            continue
        plain, cipher = plain.upper(), cipher.upper()
        if mapping.get(cipher, plain) != plain or reverse.get(plain, cipher) != cipher:
            return None
        mapping[cipher], reverse[plain] = plain, cipher

    result = "".join(mapping.get(c.upper(), "?") if c in ascii_letters else c for c in ciphertext)
    return result, mapping
```

### 2.3 Atbash

Try alphabet reversal when a clue mentions mirrors, reversal, or Atbash. [Classical cipher cases](https://github.com/ljagiello/ctf-skills/blob/main/ctf-crypto/classic-ciphers.md#atbash-cipher)

```python
from string import ascii_letters, ascii_lowercase, ascii_uppercase

def atbash(text):
    return text.translate(str.maketrans(ascii_letters, ascii_lowercase[::-1] + ascii_uppercase[::-1]))
```
