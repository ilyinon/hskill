---
name: can-bus-uds
description: >-
  Automotive CAN bus and UDS (ISO 14229 over ISO-TP) diagnostics playbook. Use when exploring a vehicle network or CAN capture: discovering ECUs, running diagnostic sessions, security access, reading data identifiers, and locating exposed data.
---

# CAN Bus and UDS Diagnostics

Scope: a bench or interface that exposes frame send/wait (candump/cansend/python-can
wrappers, or a task harness API). Prefer read-only services; do not reflash,
actuate outputs, or change vehicle state unless the task explicitly requires it.

## Bus first, prices second

- Listen before sending: capture the bus to a file and map periodic IDs,
  responders, and diagnostic request/response ID pairs first.
- Price every sweep: `ids × (timeout + wait) × retries`. A 2043-ID unicast
  sweep at 0.35 s timeout with 2 retries exceeds half an hour. Measure
  per-request latency on ~20 IDs; positive and negative UDS answers typically
  arrive within tens of milliseconds, so 0.1–0.15 s timeout with at most one
  retry is the default. Wait discipline: [time budget](../solve/references/time-budget.md).

## ECU discovery without full sweeps

- Presence check by functional addressing — one frame for everyone: the 11-bit
  functional ID `0x7DF` (e.g. payload `02 3E 00` TesterPresent or `02 10 01`
  session probe) or OBD-style broadcast patterns; every listening ECU answers
  at once. Concrete functional IDs and padding are candidates to confirm on
  the target.
- Then unicast only the discovered responders; record `request-id -> response-id`
  pairs (e.g. `0x7E0↔0x7E8`) in a file and scope every later pass to them.
- Rule out artifacts: own TX echo, a gateway relaying another bus's frames,
  responses to the scan's own TesterPresent.

## UDS workflow (ISO 14229)

- Positive response = `0x40 + SID`; negative = `7F <sid> <nrc>`. High-value
  NRCs: `11` serviceNotSupported, `12` subFunctionNotSupported, `22`
  conditionsNotCorrect, `31` requestOutOfRange, `33` securityAccessDenied,
  `35` invalidKey, `37` requiredTimeDelayNotExpired, `78` responsePending
  (keep waiting on the same request, do not re-send).
- Session ladder: `10 01/02/03` default/programming/extended; many DIDs answer
  `7E`/`7F` session NRCs in the default session. `3E 00`/`3E 80` TesterPresent
  holds a session; it pollutes other scans, so log its use.
- Security access: `27 <odd>` requestSeed → `27 <even>` sendKey. NRC `33`
  proves the level exists; look for the key algorithm in the task's own
  binary/scripts rather than brute-forcing, and respect `37` delays by running
  other probes in parallel.
- Data first: `22 <did>` — VIN `F190`, fingerprint/support DIDs `F1xx`, then
  candidate DID ranges; `23` ReadMemoryByAddress where enabled. `2E` write,
  `31` routineControl, `2F` I/O control: enumerate support through negative
  responses, exercise only when the task asks — `2F` can move actuators.
- Transfer chain `34` RequestDownload / `35` RequestUpload / `36` TransferData
  / `37` RequestTransferExit (`38` for files): the path where firmware images
  move; in read direction it can dump memory where implemented.
- ISO-TP multi-frame: first frame `10 <len>` expects your flow control
  `30 00 00`; a timeout on a fragmented answer is tooling, not a missing
  service.

## Evidence

Per claim: raw frames (timestamp, CAN ID, hex) plus the decode, session, and
security level; a bare `7F 22 33` is a lead. Controls: the same request in the
default session and a known-invalid DID, so the responder is shown to
discriminate. OEM DID catalogs and security-access specifics stay candidates
until the response set or the task's own artifacts confirm them.
