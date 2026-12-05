# Recovery decisions from file evidence

| Observation | Next check |
|---|---|
| Shared printable prefix or suffix | Measure the boundaries on files of different types and sizes. Separate the body from notes and filler. A shared wrapper alone gives no information about the cipher. |
| Magic bytes yield a short common XOR prefix | Try another format with a longer fixed header. Compare values at identical positions relative to the encrypted region. Reserve a separate file or region as a control. |
| A public binary or backup yields a plausible header but the parser fails | Check exact release asset, architecture, build, ciphertext offset, and trailer. If only the first part works, look for a changed build, split encryption, or a counter reset before extending the recovered range. |
| Only small known-plaintext regions are available | Track keystream coverage by offset. Merge ranges only when overlaps agree. Report partial recovery if requested data or format checks extend outside verified coverage. In Python, check lengths before using `zip()` for XOR, since it stops at the shorter input. |
| Some regions appear intact | Map encrypted and intact spans against structure or a clean copy. Test the stream alignment at multiple spans to distinguish position-based offsets from a counter advanced only over encrypted bytes. |
| A format parser accepts the result | Test checksums and required members or records, including data beyond the header. For a DOCX, check the ZIP members and parse the requested OOXML part. For PNG, check chunk bounds, CRCs, and the final `IEND` chunk. |

When aligned files share stream bytes, `stream = ciphertext XOR known_plaintext` and `recovered = target_ciphertext XOR stream` apply over the covered positions. CTR with repeated counters under the same key is one possible construction. File recovery establishes the shared bytes over the validated range. Identifying the primitive, mode, or actual key requires independent evidence. See [NIST SP 800-38A, §6.5 and Appendix B](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-38a.pdf).

## Recovery sources

- For a real incident, retain encrypted originals and work from copies. If an unaffected backup is available, check its integrity before restoration to a clean environment. [CISA #StopRansomware Guide](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf)
- Use the note, extension, and other local indicators to shortlist variants. Check the official catalog for an exact variant and read the tool provider's instructions, including any clean/encrypted pair requirements. Test a candidate decryptor on sample copies. Crypto Sheriff accepts sample files, so use it only with authorization to disclose those samples. [No More Ransom decryption tools](https://www.nomoreransom.org/en/decryption-tools.html) · [Europol on Crypto Sheriff](https://www.europol.europa.eu/operations-services-and-innovation/public-awareness-and-prevention-guides/no-more-ransom-do-you-need-help-unlocking-your-digital-life)
- Use format references when choosing integrity checks. ZIP member checks cover CRCs and headers. PNG chunk CRC covers the type and data, with the length used to locate the next chunk. These checks establish format integrity and are independent of a file extension. [Python ZipFile.testzip](https://docs.python.org/3/library/zipfile.html#zipfile.ZipFile.testzip) · [W3C PNG specification](https://www.w3.org/TR/png-3/#5Chunk-layout)
