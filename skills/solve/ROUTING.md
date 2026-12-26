# Technical routing

Read this only when the task does not already identify its technical topic. Select one relevant row, then the matching playbook; do not read the entire linked family. All paths are relative to this file.

| Evidence or task | Entry |
|---|---|
| Unknown application or API | [Surface mapping](../attack-surface-mapping/SKILL.md); API documentation: [API recon](../api-recon-and-docs/SKILL.md) |
| Login, reset, session | [Authentication](../authbypass-authentication-flaws/SKILL.md); JWT signing/key/claims: [validation](../jwt-oauth-token-attacks/SKILL.md); federation: [OAuth/OIDC](../oauth-oidc-misconfiguration/SKILL.md) or [SAML](../saml-sso-assertion-attacks/SKILL.md) |
| Object, tenant, or function permissions | [IDOR](../idor-broken-object-authorization/SKILL.md); API-specific: [BOLA](../api-authorization-and-bola/SKILL.md) |
| Input evaluated by an interpreter; type unclear | [Injection routing](../injection-checking/SKILL.md) |
| Search/filter parameters leak data one character at a time (LIKE wildcards, Ransack) | [ORM search injection](../orm-search-injection/SKILL.md) |
| URL fetched by server | [SSRF](../ssrf-server-side-request-forgery/SKILL.md) |
| XML/SVG/Office parsing | [XXE](../xxe-xml-external-entity/SKILL.md); stylesheet transform: [XSLT](../xslt-injection/SKILL.md) |
| Upload, preview, filename, download | [Upload workflow](../upload-insecure-files/SKILL.md); file path/include: [traversal](../path-traversal-lfi/SKILL.md) |
| Money, quota, approval, one-time action | [Business logic](../business-logic-vulnerabilities/SKILL.md); concurrency: [race](../race-condition/SKILL.md) |
| GraphQL or real-time API | [GraphQL](../graphql-and-hidden-parameters/SKILL.md) or [WebSocket](../websocket-security/SKILL.md) |
| Browser origin, embedding, or cache boundary | [Auth/browser routing](../auth-sec/SKILL.md); page embedding: [clickjacking](../clickjacking/SKILL.md); cache policy: [web caching](../web-cache-deception/SKILL.md) |
| HTTP message framing and proxy translation in owned source or configuration | [HTTP/1.1 framing policy](../request-smuggling/references/diagnostics.md#verify-framing-policy-at-each-hop); [HTTP/2 boundary review](../http2-specific-attacks/references/diagnostics.md#review-the-protocol-boundary-defensively) |
| Exposed service or middleware | [Service playbook](../unauthorized-access-common-services/SKILL.md), only the identified service section |
| Active Directory / Windows | [Kerberos](../active-directory-kerberos-attacks/SKILL.md), [ACL](../active-directory-acl-abuse/SKILL.md), [AD CS](../active-directory-certificate-services/SKILL.md); local host: [Windows privilege](../windows-privilege-escalation/SKILL.md) |
| Linux / macOS / container / Kubernetes | [Linux privilege](../linux-privilege-escalation/SKILL.md), [macOS controls](../macos-security-bypass/SKILL.md), [container](../container-escape-techniques/SKILL.md), [Kubernetes](../kubernetes-pentesting/SKILL.md) |
| Mobile application | [Android](../android-pentesting-tricks/SKILL.md) or [iOS](../ios-pentesting-tricks/SKILL.md) |
| Binary, VM, or memory corruption | [Binary protections](../binary-protection-bypass/SKILL.md), [VM reversing](../vm-and-bytecode-reverse/SKILL.md), [symbolic execution](../symbolic-execution-tools/SKILL.md); stack or heap: [ROP](../stack-overflow-and-rop/SKILL.md) or [heap](../heap-exploitation/SKILL.md) |
| Cryptographic construction | Substitution/transposition text: [classical](../classical-cipher-analysis/SKILL.md); cipher modes/XOR: [symmetric](../symmetric-cipher-attacks/SKILL.md); modular public-key parameters: [RSA](../rsa-attack-techniques/SKILL.md); digest/MAC: [hash](../hash-attack-techniques/SKILL.md); bounded algebra/leaked bits: [lattice](../lattice-crypto-attacks/SKILL.md) |
| PRNG outputs, MT19937/LCG state or next-word prediction, including truncated/modular/interval observations | [Symmetric/PRNG](../symmetric-cipher-attacks/SKILL.md); inspect the observation contract, then [lattice](../lattice-crypto-attacks/SKILL.md) for truncated outputs |
| Memory dump, capture, hidden data | [Memory](../memory-forensics-volatility/SKILL.md), [PCAP](../traffic-analysis-pcap/SKILL.md), [steganography](../steganography-techniques/SKILL.md) |
| CAN bus traffic, vehicle network, or UDS diagnostic sessions | [CAN/UDS](../can-bus-uds/SKILL.md) |
| Filesystem copy with files encrypted by ransomware | [Ransomware file recovery](../ransomware-file-recovery/SKILL.md) for local artifact analysis, known-plaintext recovery, and file validation |
| AI application or smart contract | [AI/ML](../ai-ml-security/SKILL.md), [LLM](../llm-prompt-injection/SKILL.md), [Solidity](../smart-contract-vulnerabilities/SKILL.md), [DeFi](../defi-attack-patterns/SKILL.md) |

For a narrower unlisted topic, search sibling directory names first (`rg --files` with a specific topic filter), then inspect that topic's description. These rows are navigation, not a checklist or automatic authorization to execute techniques.

## OSINT

| Evidence or task | Entry |
|---|---|
| Archived page, missing media, or text printed on an archived card | [Web archives](../osint-web-archives/SKILL.md) |
| Fragmented scan or object identifier expected to lead to a photo | [Follow an identifier](../osint-media-search/references/identifier-trails.md) |
| Find where a photo or video appeared, identify an object, or trace a repost | [Media search](../osint-media-search/SKILL.md) |
| Locate a scene or bound its date using landmarks and dated imagery | [Geolocation](../osint-geolocation/SKILL.md) |
