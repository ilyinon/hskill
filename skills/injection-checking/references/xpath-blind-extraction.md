# Blind XPath extraction

Use after a parameter is confirmed injectable and a boolean difference is
observed. Do not spend requests mapping the whole document when the task only
needs one answer (for example an administrator password or validation string).

## Stop and price the extraction first

- Identify the exact field that can answer the task before extracting anything.
  If an exposed value is validated by the platform, test that candidate once
  instead of enumerating every user or hidden node.
- Estimate the batch as `positions × (ceil(log2(alphabet)) + 1)` requests.
  Measure one position as a pilot; if the estimate exceeds the task budget
  (five minutes or 100 requests per branch), narrow the field/alphabet or
  switch approach instead of starting a serial sweep.
- Run the whole extraction in one Python process over a keep-alive HTTP client
  (`http.client.HTTPConnection` or `requests.Session`) with an enforced
  deadline, parsing each response in memory. Never spawn a separate
  `curl`+`grep` per probe. Send one probe at a time unless measured throughput
  permits more; on a timeout, connection reset, 429, or 5xx, retry at most
  twice with exponential backoff (0.5s, then 1s), then stop and reassess
  instead of increasing load.

## Build a full alphabet from observed material

Never use only letters from tag names plus digits: that omits uppercase and
punctuation and turns every such byte into `UNKNOWN`. Build candidate
expressions whose string value is one character from:

- observed field and element values in the same document, such as usernames,
  emails, roles, and known passwords (these contain `@`, `.`, `-`, `_`, etc.);
- substrings of element names such as `substring(name(//user[1]/email), 4, 1)`;
- digits via `string(0)` … `string(9)`.

Reference known fields without string literals so quote escaping does not block
you. Deduplicate candidate expressions by the character they produce and verify
one known character as a control before trusting the alphabet. If a position
does not match any candidate, treat it as missing evidence — inspect the raw
response and expand the alphabet from observed data; never fill it with a
guess or pretend the alphabet is alphanumeric-only.

## Use subset membership and binary search

For position `P` of a field, turn a candidate expression `E` into the predicate
`substring(FIELD, P, 1) = E`. Test a whole subset in one boolean query with OR:

```text
substring(//user[2]/password,P,1)=E1 or substring(//user[2]/password,P,1)=E2 ...
```

Sort the candidate alphabet and binary-search it by testing the lower half at
each step (`low..mid`): a true result keeps the lower half, false moves to
`mid+1..high`. Confirm the final one-character candidate with one equality
query before accepting it. A 64-character alphabet costs 6 split queries + 1
confirmation per character, about 7 requests instead of dozens of sequential
candidate probes.

```python
def extract_char(field, pos, candidates, oracle):
    if not oracle(membership(field, pos, candidates)):
        return None  # not in alphabet: inspect evidence and expand it
    lo, hi = 0, len(candidates) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if oracle(membership(field, pos, candidates[lo:mid + 1])):
            hi = mid
        else:
            lo = mid + 1
    candidate = candidates[lo]
    return candidate if oracle(equality(field, pos, candidate)) else None
```

Here `membership` builds the OR of equalities for the slice, `equality` builds
one equality, and `oracle` sends one request and returns whether the true
branch was observed. Cache completed characters; do not re-extract them after a
context compaction.

## Confirm and finish

Once the candidate value is assembled, validate it once against the
application's expected proof (flag submission, validation form, or a direct
comparison the challenge exposes). Treat a recovered password or token as the
validation-string candidate even when it lacks flag formatting such as
`flag{...}`; do not dismiss it as an ordinary credential and continue to hidden
nodes before submitting it once. If validation fails, re-check unknown positions
and the alphabet from raw responses before expanding to unrelated fields or
hidden nodes.
