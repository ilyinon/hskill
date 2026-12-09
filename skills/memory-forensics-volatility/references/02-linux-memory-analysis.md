# memory-forensics-volatility technical reference

For other original section numbers, use the [entry index](../SKILL.md#references).

## 4. LINUX MEMORY ANALYSIS

### Volatility 3 Symbols

Read the full kernel banner from the image. Use an ISF whose banner matches exactly, including the build. If a trusted matching ISF is unavailable, generate one from that build's debug `vmlinux` and, when available, matching `System.map`. Keep it under a separate symbol root. After provisioning symbols locally, run a baseline inventory offline before specialized plugins. [Public recipe](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/main/skills/forensics/volatility3-memdump/SKILL.md#symbol-fallback-for-linux-dumps) · [Volatility Linux tutorial](https://volatility3.readthedocs.io/en/stable/getting-started-linux-tutorial.html)

```bash
vol --offline -f mem.lime banners.Banners
mkdir -p symbols/linux
# Generation fallback. Use files from the captured build and omit --system-map if unavailable.
dwarf2json linux --elf vmlinux --system-map System.map > symbols/linux/kernel.json
vol --offline -s ./symbols -f mem.lime linux.pslist.PsList
```

If symbol or layer validation fails, record the banner and exact error. A banner hit by itself establishes a candidate kernel build. Verify it with a basic inventory.

### Recover a File from Linux Page Cache

Use `Files` to locate a specific path and inode. Check `CachedPages` and `InodeSize`. Recover the selected file with `InodePages` and inspect the page listing and output with the expected format parser. Missing pages can leave holes, so the logical file length alone does not establish completeness. [Page-cache plugin source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/linux/pagecache.html)

```bash
vol --offline -s ./symbols -f mem.lime linux.pagecache.Files
mkdir -p extracted
vol --offline -s ./symbols -f mem.lime -o extracted linux.pagecache.InodePages --find /absolute/path/in/image --dump
```

### Process and Kernel Inventory

```bash
# Vol2 (requires Linux profile)
vol.py -f mem.lime --profile=LinuxProfile linux_pslist
vol.py -f mem.lime --profile=LinuxProfile linux_pstree
vol.py -f mem.lime --profile=LinuxProfile linux_netstat
vol.py -f mem.lime --profile=LinuxProfile linux_bash        # bash history
vol.py -f mem.lime --profile=LinuxProfile linux_enumerate_files
vol.py -f mem.lime --profile=LinuxProfile linux_proc_maps -p PID
vol.py -f mem.lime --profile=LinuxProfile linux_malfind

# Vol3
vol --offline -s ./symbols -f mem.lime linux.pslist
vol --offline -s ./symbols -f mem.lime linux.pstree
vol --offline -s ./symbols -f mem.lime linux.bash
vol --offline -s ./symbols -f mem.lime linux.malware.check_afinfo     # protocol function pointers
vol --offline -s ./symbols -f mem.lime linux.malware.check_syscall    # syscall table
vol --offline -s ./symbols -f mem.lime linux.malware.tty_check        # TTY callbacks
```

### Building Linux Profiles (Vol2)

```bash
cd volatility/tools/linux
make
# Creates module.dwarf + System.map → zip as profile
zip LinuxProfile.zip module.dwarf /boot/System.map-$(uname -r)
# Place in volatility/plugins/overlays/linux/
```

---

## 5. MALWARE INDICATORS IN MEMORY

| Lead | Corroborating check |
|---|---|
| Process present only in a scanning view | Compare object addresses in the same space, lifetimes, thread or handle evidence, and coverage. |
| Unexpected parent or process name | Check executable path, arguments, creation time, and possible parent exit or PID reuse. |
| Private executable range, PE header, or loader-list mismatch | Check VAD backing, readable bytes, module and thread context, and benign sources of executable memory. |
| Unusual connection | Match the owning process instance and connection time. Compare with supplied PCAP, DNS, firewall, or event records. |
| Unexpected kernel callback or syscall entry | Check symbol compatibility and map the address to known kernel or module ranges. |

[Forensic correlation scenarios](https://github.com/autohandai/community-skills/blob/main/performing-memory-forensics-with-volatility3/SKILL.md#common-scenarios)

### Normal Parent-Child Relationships (Windows)

```
System (4)
└── smss.exe
    └── csrss.exe
    └── wininit.exe
        └── services.exe
            └── svchost.exe (multiple)
            └── spoolsv.exe
        └── lsass.exe
    └── winlogon.exe
        └── explorer.exe
            └── user applications
```

---

## 6. DECISION TREE

```
Memory dump acquired — need to analyze
│
├── What was captured?
│   ├── Process-only dump → debugger or parser for that format
│   ├── VM snapshot → keep memory and matching metadata together (§1)
│   └── Full-system image
│       ├── Windows → windows.info then a process baseline (§3)
│       └── Linux → banners.Banners, exact ISF, then a process baseline (§4)
│
├── Malware investigation?
│   ├── Compare process views and verify the instance and lifetime (§3 Step 2)
│   ├── Check parent-child: pstree (suspicious spawning?) (§5)
│   ├── Correlate malfind leads with VAD and process context (§3 Step 5)
│   ├── Check DLLs: ldrmodules (unlinked?) (§3 Step 4)
│   ├── Attribute network artifacts by process instance and time (§3 Step 3)
│   └── Extract suspicious files: dumpfiles (§3 Step 7)
│
├── Credential recovery?
│   ├── SAM hashes → hashdump (§3 Step 6)
│   ├── LSA secrets → lsadump (§3 Step 6)
│   ├── Cached domain creds → cachedump (§3 Step 6)
│   └── Plaintext passwords → mimikatz plugin (§3 Step 6)
│
├── Incident timeline?
│   ├── timeliner for comprehensive timeline (§3 Step 10)
│   ├── cmdscan / consoles for command history (§3 Step 9)
│   ├── userassist for program execution (§3 Step 8)
│   └── Cross-reference with PCAP timeline (→ traffic-analysis-pcap)
│
├── CTF / flag hunting?
│   ├── Known flag prefix → try a targeted string search and verify context
│   ├── Windows file clue → filescan and a verified object address (§3 Step 7)
│   ├── Console clue → cmdscan on a supported Windows build (§3 Step 9)
│   ├── Clipboard: clipboard plugin
│   ├── Screenshots: screenshot plugin
│   └── Environment vars: envars plugin
│
└── Linux-specific?
    ├── linux.bash for shell history (§4)
    ├── linux.malware.check_syscall for syscall table checks (§4)
    └── linux.pagecache.Files and InodePages for cached files (§4)
```
