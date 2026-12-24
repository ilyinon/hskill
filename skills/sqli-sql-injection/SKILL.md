---
name: sqli-sql-injection
description: >-
  SQL injection playbook. Use when input reaches SQL queries, authentication logic, sorting, filtering, reporting, or DB-specific blind and out-of-band execution paths.
---

# Sqli Sql Injection

## Working approach

- Trace input to the actual query builder, database, driver, and parameter binding
- Compare a benign baseline with a syntax/semantic control appropriate to that sink
- Establish query-structure control before selecting extraction or escalation details.
- Use `curl` or `http.client` for live HTTP probes; a stalled `requests` POST is a transport problem, switch after the first timeout.

## Evidence and limits

Input changes SQL structure or query semantics beyond the intended parameter value with reproducible evidence.

An error, quote reflection, or single delayed response is insufficient; correctly bound values are different from dynamically concatenated identifiers or clauses.

## Solving decisions

When a prerequisite is unclear or an attempt fails, use [diagnostics](./references/diagnostics.md) to choose the next discriminating check. For a complete change-of-approach example with controls and a checked result, read the matching [worked case](./references/worked-cases.md). Keep the requested goal and remaining unproved edges explicit.

When the task title, source, or a response mentions SQL injection, `filter bypass`, a WAF, blocked keywords or characters, or `attack detected`, first run one targeted `search_infosec` query with the observed engine, input position, and filter behavior. Then read the [WAF bypass matrix](./references/03-waf-bypass-matrix.md), match the observed filter to its blocked-character rows before sending broad payload batches, and keep one baseline and one changed bypass variable per check.

## Second-order injection

For a stored value reused by a later query, map the path `storage sink → trigger page → query type → controllable clause → auth/session effect`. When the trigger is an `UPDATE`, treat a working field change as a write primitive: before resetting or extracting long secrets, test whether the same injection can modify the target's password or role, add a stacked statement, or change login/session behavior. Confirm the `SET`/`WHERE` shape from behavior instead of assuming one working field is the only writable column.

If a stored username changes your own row in an `UPDATE ... WHERE username='$stored'`, immediately try a target-prefixed comment payload (for example `admin'#` or `admin'-- -`) with the same normal action, then verify the target row changed and use the application's login or reset flow. Use an accepted comment even when keyword filters block `union` and `-- -`; do not pivot to UNION extraction once a write to the target row works. Verify recovered values in chunks that fit the observed input-length limit.

Before extracting a long secret (for example a 40-character hash) through a blind oracle, prove it is usable or crackable, or find the shorter write/session path. Record state-mutating probes and extraction checkpoints in `work/NOTES.md`; do not reset the database until the write primitive and remaining branches have been checked.

## References

Choose the reference matching the current step; do not preload the catalog. Original section numbers are retained below. Select engine, version, and prerequisites before using examples; version/vendor tables are candidates to verify.

| Current need / original sections | Read selectively |
|---|---|
| 1. QUICK START; 1. DETECTION — SUBTLE INDICATORS; 2. DATABASE FINGERPRINTING; 3. UNION-BASED DATA EXTRACTION; 4. BLIND INJECTION — INFERENCE TECHNIQUES | [Read](./references/01-quick-start.md) |
| 5. OUT-OF-BAND (OOB) EXFILTRATION — CRITICAL; 6. ESCALATION — OS COMMAND EXECUTION; 7. SECOND-ORDER INJECTION; 8. PARAMETERIZED QUERY BYPASS SCENARIOS; 9. FILTER EVASION TECHNIQUES; 10. DATABASE METADATA EXTRACTION; 11. STORED PROCEDURE ABUSE; 12. QUICK REFERENCE — INJECTION TEST STRINGS | [Read](./references/02-out-of-band-oob-exfiltration-critical.md) |
| 13. WAF BYPASS MATRIX; 14. WAF BYPASS MATRIX — **read first** when WAF/filter bypass is named or input is blocked | [Read](./references/03-waf-bypass-matrix.md) |
| Advanced: SQL Injection — Extended Scenarios & Real-World Cases | [Read](./SCENARIOS.md) |
| Advanced: SQLMap Advanced Workflow & Deep SQL Injection Techniques | [Read](./SQLMAP_ADVANCED.md) |
