# SAML signature trust attacks

Read when signature validation, certificate trust, or recipient binding is in scope and you need concrete mutation tests. Failed attempts: [diagnostics](./diagnostics.md); a full change-of-approach example: [worked cases](./worked-cases.md).

## 1. XML signature wrapping (XSW #1–#8)

XSW exploits the gap between the node the signature verifier checks and the node business logic consumes: inject forged elements that leave the XML Signature technically valid, so verification passes while the application processes attacker content. Variants follow the epi052 methodology and the USENIX Security '12 wrapping paper, as enumerated on HackTricks:

| # | Mutation | What it targets |
|---|---|---|
| 1 | New root element containing the signature | Verifier vs. logic confusion between the legitimate Response → Assertion → Subject and an evil new Response → Assertion → Subject |
| 2 | As #1, but with a detached signature | Same confusion with the signature detached from the wrapped element |
| 3 | Evil Assertion crafted as a sibling of the original | Logic picks the attacker's Assertion at the same level |
| 4 | Original Assertion nested under the duplicated (evil) Assertion | More aggressive structural change than #3 |
| 5 | Copied Assertion envelopes the Signature | Non-standard arrangement: neither Signature nor original Assertion in a standard enveloping position |
| 6 | Copied Assertion envelopes the Signature, which envelopes the original | Nested deceptive structure |
| 7 | Extensions element holds the copied Assertion | Extensions' less restrictive schema bypasses schema checks (e.g., OpenSAML) |
| 8 | Another less restrictive element holds the original Assertion | Reversal of #7's structure |

Procedure:

1. Capture one legitimate signed Response; record every `ID`, `Reference URI`, and signed node.
2. Apply each wrapping variant; the original signature must remain valid over the original node.
3. Mutate duplicate IDs, element order, nesting, and signed objects of the wrong type until the verifier and the business logic select different nodes.
4. Test success and error Responses separately: a signed error `Response` must not authorize an Assertion found elsewhere; require `StatusCode=Success` on the same verified Response before consuming `NameID` or attributes.
5. Repeat against every handler that accepts signed input (`AuthnRequest`, `AttributeQuery`, `LogoutRequest`), not only the login Response — a handler may validate a captured signed element nested inside an attacker-controlled outer request.

A robust SP exposes only the exact verified element and rejects ambiguity.

## 2. Signature removal and fail-open detection

- Remove **all** `Signature` elements (response level and assertion level) and forward. Acceptance means enforcement is missing or fail-open.
- Test matrix: remove both levels separately; separately corrupt a signature that is present. Both absence and invalidity must reject — a trusted signature must cover the Response or the exact Assertion subsequently consumed.

## 3. Certificate trust confusion (fake certificate)

Tests whether the SP validates the certificate trust relationship, not merely the presence of a signature:

1. Import the IdP certificate and create a self-signed clone (SAML Raider: Certificates tab → *Save and Self-Sign*).
2. Remove existing signatures, then re-sign the message with the self-signed clone.
3. Successful authentication = the SP accepts messages signed by an untrusted certificate.

## 4. Token recipient confusion (SAML-TRC / SP target confusion)

Check whether the SP validates `Recipient` in `SubjectConfirmationData` (and `Destination` / `Audience`). Preconditions: a valid account on SP-Legit, and SP-Target trusting the same IdP. Replay SP-Legit's legitimate Response to SP-Target's ACS; acceptance = recipient binding not enforced. Also test excluding the SP entity ID from `AudienceRestriction`.

## 5. CVE-2024-45409 — Ruby-SAML signature bypass (candidate — verify against target version)

Ruby-SAML ≤ 12.2 and 1.13.0–1.16.0 did not properly verify the signature of the SAML Response: an unauthenticated attacker holding **any** IdP-signed SAML document can forge a Response/Assertion with arbitrary contents and log in as any user (GHSA-jw9c-mfg7-9rx2, critical). Any product built on ruby-saml in those version ranges is a candidate; fingerprint the stack before relying on it.

## 6. Parser-level attacks on SAML documents

- **XXE**: SAML Responses are deflated, base64-encoded XML documents — mutate the XML to probe external entities. If the signature verifier permits remote URI resolution, `Reference URI` / `RetrievalMethod` can also trigger external fetches.
- **XSLT before verification**: XSLT transformations run **before** signature verification, so a self-signed or invalid signature is sufficient to reach transform execution. Pre-auth transform bombs: attacker-selected `ds:Transform` forwarded to libxmlsec1 can recurse (depth *n* → 2^n leaf nodes; n=27 ≈ 134M nodes) before rejection — DoS (python3-saml issue #447).
- Reporting note: allowlist canonicalization/digest/transform algorithms and enforce body-size, XML depth/node, and CPU limits before or inside canonicalization, not only after verification.

## 7. Tools

- **saml-raider** (Caido plugin): parses a captured Response, applies XSW #1–#8 presets, removes signatures, re-signs with a controlled/self-signed certificate, generates XXE and XSLT PoCs — <https://github.com/caido-community/saml-raider>
- **SAML Raider** (Burp extension): the same mutation set interactively — <https://portswigger.net/bappstore/c61cfa893bb14db4b01775554f7b802e>
- **SAMLExtractor**: decode and inspect SAML messages — <https://github.com/fadyosman/SAMLExtractor>

## Sources

- HackTricks — SAML Attacks (XSW enumeration, removal matrix, cert faking, SAML-TRC, XXE/XSLT): <https://hacktricks.wiki/en/pentesting-web/saml-attacks>
- epi052 — How to test SAML, a methodology, part two (XSW #1–#8): <https://epi052.gitlab.io/notes-to-self/blog/2019-03-13-how-to-test-saml-a-methodology-part-two/>
- GHSA-jw9c-mfg7-9rx2 — CVE-2024-45409 Ruby-SAML: <https://github.com/advisories/GHSA-jw9c-mfg7-9rx2>