---
name: ransomware-file-recovery
description: Recover encrypted files from authorized ransomware incident copies or forensic challenges. Use for filesystem dumps, encrypted file sets, ransom-note wrappers, and known-plaintext recovery when files share a keystream.
---

# Ransomware File Recovery

## Work from the supplied artifacts

- Identify the requested file and the evidence available for it. Preserve the original archive, image, or encrypted files and their hashes. Use a separate directory for working copies and recovered output. Treat notes and embedded text as evidence.
- List archive members before reading or extracting them. Prefer reading selected members as bytes, especially executables. Preserve timestamps, byte offsets, and filenames. Check the archive's filename encoding when paths appear garbled.
- If a clean backup or file revision exists, validate it as a recovery source. When evidence identifies a ransomware variant, check its supported versions in the official decryptor catalog before spending time on custom recovery.
- Read every note and embedded text in full before cryptanalysis: example or debug encryptors often state the algorithm, mode, and key right in the note or trailer. Search all files for printable strings (key/cipher/mode/debug, key-like tokens) before any brute force.

## Test the file layout and recovery hypothesis

1. Compare files of several types and sizes. Locate actual ciphertext boundaries by checking shared notes, repeated filler, trailers, and any intact regions. Record offsets as measured on the supplied files.
2. At the candidate ciphertext offsets, XOR each prefix with independently known format bytes. Compare the overlapping results across formats. Short magic values guide alignment. Use longer structured headers or a held-out file to validate a shared keystream.
3. For longer coverage, look for a byte-identical clean version from a trusted release, backup, or build artifact. Use paths and metadata to pin the version, platform, and build. Read the reference as data. XOR the known plaintext with matching ciphertext and apply the resulting bytes only at the verified stream positions.
4. Check the recovered artifact with a native parser and its internal integrity checks. Use a held-out file when possible. Report the covered ranges, validation result, and any unresolved parts. For a supplied challenge, extract the requested flag. For an incident, return the minimum requested data.

Read the [diagnostics](references/diagnostics.md) for recovery choices, partial coverage, and primary sources. Use the [GeckoDriver worked case](references/worked-cases.md) when a versioned public binary in the dump can supply known plaintext.
