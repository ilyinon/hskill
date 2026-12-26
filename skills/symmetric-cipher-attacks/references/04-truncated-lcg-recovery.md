# Recover LCG/PRNG state from truncated or partial outputs

Use when a linear congruential generator (LCG) or similar integer recurrence is
known, but the target exposes only upper bits, modular residues, or intervals
of its outputs and the goal is state recovery or next-output prediction.

## Observation contract

Write down before choosing a solver:

- recurrence `x_{i+1} = (a * x_i + c) mod m`, modulus `m`, and whether the
  multiplier/addend are known or must be recovered;
- output transform `y_i = x_i >> k` (top bits), `x_i & (2^k - 1)` (low bits),
  `y_i mod q`, or an interval `lo <= y_i mod q <= hi`;
- which draws are consecutive, which are skipped, and how many outputs one
  target interaction reveals;
- whether a new session regenerates the seed. Capture enough consecutive
  observations from the same stream before solving.

Do not assume a truncated generator is recoverable from too few observations.
If only residues are visible, a single match may give less than 64 bits of
constraint; use another full interaction on the same session/stream rather than
tuning a solver on insufficient data.

## Exact or high-bit outputs: lattice CVP

For full outputs `x_i` (or enough exact high bits after rewriting
`x_i = 2^k * y_i + u_i`, `0 <= u_i < 2^k`), build the modular lattice in
dimension `n` with rows:

```text
(1, a mod m, a^2 mod m, ..., a^(n-1) mod m)
m * e_1, m * e_2, ..., m * e_(n-1)
```

The lattice vector for candidate `x0` has coordinates close to
`t_i = (2^k * y_i - c_i) mod m`, where `c_0 = 0` and
`c_(i+1) = (a * c_i + c) mod m`. Recover the closest vector with an
LLL-reduced basis and CVP (or a Kannan embedding) using `fpylll` or Sage's
integer matrices. The recovered coordinate gives `x0`; replay the recurrence
against every observed output before using any prediction.

Use exact integer arithmetic. Check the candidate on an independent withheld
draw or later match; a short vector or a single matching output is not enough.

## Modular or interval observations: split integer encoding

When only `y_i mod q_i = r_i` or `lo_i <= y_i mod q_i <= hi_i` is known, exact
high bits are unavailable and a plain CVP target is missing. For modulus `2^m`
and `y_i = x_i >> k`, write:

```text
x_i = 2^k * y_i + u_i,       0 <= u_i < 2^k
a * (2^k * y_i + u_i) + c = 2^k * y_(i+1) + u_(i+1) + 2^m * carry_i
y_i = q_i * t_i + r_i        (residue equality)
lo_i <= y_i - q_i * t_i <= hi_i   (interval observation)
```

These constraints are linear over integers when `y_i`, `u_i`, `t_i`, and
`carry_i` are integer variables. Use an integer solver (`z3.Int`, a MILP
engine, or CP-SAT) and include every observed residue/interval. Avoid starting
with a 64-bit `BitVec` encoding of `% q` and a long multiplication chain when a
linear split is available; bit-vector solvers often time out even on a known
seed trace.

For an oracle that returns a selected index from weighted choices, the interval
is the weight range of the selected item, not the whole modulus. Include both
shuffle residues and selection intervals; using only power-of-two moduli
throws away most of the observation.

## Validation and branch limit

Before applying a solver to the target, run it on a locally generated trace
whose seed is known and verify it recovers the seed and predicts a withheld
next output. A failure on that trace means the model, offsets, or encoding is
wrong; fix those before collecting more data. Keep a wrong-seed or altered-trace
control to catch a solver that accepts everything.

Treat solver rewrites as one branch: bit-vector, integer-linear, MILP, and
lattice formulations of the same unexplained state are not new hypotheses. Cap
the branch at two or three formulations or ten minutes without a verified
known-seed recovery; then stop, use the reference method, collect more
consecutive observations, or choose a different route.

## Environment checks

Check the task's configured virtual environment for `z3`, `fpylll`, `numpy`,
and MILP packages before writing a pipeline. A Sage wrapper can depend on a
container or daemon that is unavailable; `fpylll`/`z3` imported directly from
the project venv often work when the wrapper fails. Record the engine, version,
seed validation result, and the withheld check next to the recovered state.
