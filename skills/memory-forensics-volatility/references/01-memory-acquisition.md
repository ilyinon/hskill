For other original section numbers, use the [entry index](../SKILL.md#references).


# SKILL: Memory Forensics — Expert Analysis Playbook

> **AI LOAD INSTRUCTION**: Expert memory forensics techniques using Volatility 2 and 3. Covers memory acquisition, OS identification, process analysis (hidden process detection), network connections, DLL/module analysis, code injection detection (malfind), credential extraction, file carving, registry analysis, and timeline generation. Base models miss the Vol2/Vol3 command differences, malware indicator patterns, and Linux-specific memory analysis.

## 0. RELATED ROUTING

Before going deep, consider loading:

- [traffic-analysis-pcap](../../traffic-analysis-pcap/SKILL.md) for correlating network artifacts with memory findings
- [steganography-techniques](../../steganography-techniques/SKILL.md) if hidden data suspected in extracted files
- [windows-privilege-escalation](../../windows-privilege-escalation/SKILL.md) for understanding post-exploitation artifacts in memory

### Quick Reference

Also load [VOLATILITY_CHEATSHEET.md](../VOLATILITY_CHEATSHEET.md) when you need:
- Vol2 vs Vol3 command comparison table
- Common plugin sequences for specific investigation types

---

## 1. MEMORY ACQUISITION

### Linux

```bash
# LiME (Linux Memory Extractor) — kernel module
insmod lime.ko "path=/tmp/mem.lime format=lime"

# AVML (Microsoft's open-source)
./avml /tmp/mem.lime
```

`/proc/kcore` exposes an ELF view of kernel memory. Use a validated acquisition tool for physical RAM. [Linux kcore implementation](https://github.com/torvalds/linux/blob/master/fs/proc/kcore.c)

### Windows

```bash
# WinPmem
winpmem_mini_x64.exe memdump.raw

# FTK Imager (GUI) — capture memory to file

# DumpIt (single-click memory dump)
DumpIt.exe

# Comae (MagnetRAM)
MagnetRAMCapture.exe /output memdump.raw
```

### Virtual Machines

```bash
# VMware: .vmem file in VM directory (suspend VM first)
# VirtualBox: VBoxManage debugvm "VM_NAME" dumpvmcore --filename mem.raw
# KVM/QEMU: virsh dump DOMAIN memdump --memory-only
# Hyper-V: checkpoint VM → inspect .bin files
```

For supplied VMware snapshots, keep the matching `.vmem` and `.vmss` or `.vmsn` together. Inspect the snapshot metadata and select a compatible conversion path if Volatility cannot read the original pair. Work from copies and record any conversion. [VMware snapshot case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-forensics/disk-and-memory.md#vmware-snapshot-forensics)

---

## 2. VOLATILITY 2 vs 3

| Concept | Volatility 2 | Volatility 3 |
|---|---|---|
| Profile system | `--profile=Win10x64_19041` | Auto-detected (symbol tables) |
| Image info | `imageinfo` | `windows.info` or `banners.Banners` for a Linux banner |
| Process list | `pslist` | `windows.pslist` |
| Network | `netscan` / `connections` | `windows.netscan` / `windows.netstat` |
| DLLs | `dlllist` | `windows.dlllist` |
| Suspicious process memory | `malfind` | `windows.malware.malfind.Malfind` |
| Hashes | `hashdump` | `windows.hashdump` |
| Files | `filescan` | `windows.filescan` |
| Registry | `hivelist` / `printkey` | `windows.registry.hivelist` / `windows.registry.printkey` |
| Install | `pip2 install volatility` | `pip3 install volatility3` |

---

## 3. ANALYSIS METHODOLOGY

### Step 1: Identify the Capture and OS

Verify the container and architecture. A supported full-system crash dump can go to Volatility. A single-process minidump or core needs a debugger or parser for that format. For Volatility 3, check `vol -h` and `vol <plugin> -h` for the installed release. Establish a basic inventory before interpreting an empty specialized result. [Volatility 3 Memdump Analysis](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/main/skills/forensics/volatility3-memdump/SKILL.md#identify-the-os)

```bash
# Vol2
vol.py -f mem.raw imageinfo
vol.py -f mem.raw kdbgscan

# Vol3
vol -f mem.raw windows.info
vol -f mem.raw banners.Banners
```

### Step 2: Process Listing — Hidden Process Detection

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE pslist       # EPROCESS linked list
vol.py -f mem.raw --profile=PROFILE psscan       # pool tag scan (finds unlinked)
vol.py -f mem.raw --profile=PROFILE pstree       # parent-child hierarchy

# Vol3
vol -f mem.raw windows.pslist
vol -f mem.raw windows.psscan
vol -f mem.raw windows.pstree
vol -f mem.raw windows.malware.psxview.PsXView  # additional enumeration views
```

Treat a scan-only process as a lead. Check its creation and exit times, object address in the same address space, and independent thread or handle evidence. Exited processes, stale allocations, and capture gaps can explain discrepancies. [PsXView source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/malware/psxview.html)

### Step 3: Network Connections

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE netscan      # TCP/UDP endpoints
vol.py -f mem.raw --profile=PROFILE connections   # XP/2003 only
vol.py -f mem.raw --profile=PROFILE connscan      # closed connections

# Vol3
vol -f mem.raw windows.netscan
vol -f mem.raw windows.netstat
```

### Step 4: DLL / Module Analysis

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE dlllist -p PID
vol.py -f mem.raw --profile=PROFILE ldrmodules -p PID   # find unlinked DLLs

# Vol3
vol -f mem.raw windows.dlllist --pid PID
vol -f mem.raw windows.malware.ldrmodules.LdrModules --pid PID
```

Compare the mapped region with each loader list for the same process. Confirm readability and inspect the mapping and backing file before attributing injection. [LdrModules source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/malware/ldrmodules.html)

### Step 5: Code Injection Detection (Malfind)

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE malfind -p PID
vol.py -f mem.raw --profile=PROFILE malfind -D /tmp/dump/   # dump injected sections

# Vol3
vol -f mem.raw windows.malware.malfind.Malfind --pid PID
```

Check candidate regions against VAD permissions, mapping, readable bytes, and process context. Correlate with thread or module evidence before attributing injection. [Malfind source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/malware/malfind.html)

### Step 6: Credential Extraction

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE hashdump      # SAM hashes
vol.py -f mem.raw --profile=PROFILE lsadump       # LSA secrets
vol.py -f mem.raw --profile=PROFILE cachedump     # domain cached creds
vol.py -f mem.raw --profile=PROFILE mimikatz      # (plugin) plaintext creds

# Vol3
vol -f mem.raw windows.hashdump
vol -f mem.raw windows.lsadump
vol -f mem.raw windows.cachedump
```

### Step 7: File Extraction

Set `file_object` to the verified `_FILE_OBJECT` address and record its plugin and address space.

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE filescan | grep -i "password\|secret\|flag"
vol.py -f mem.raw --profile=PROFILE dumpfiles -Q OFFSET -D /tmp/dump/

# Vol3
vol -f mem.raw windows.filescan
mkdir -p extracted
vol -f mem.raw -o extracted windows.dumpfiles --virtaddr "$file_object"
# Use --physaddr instead for a verified physical _FILE_OBJECT address.
```

A file name match can survive when its cached pages are missing. Record partial recoveries and validate usable bytes with the expected format parser. [DumpFiles source](https://volatility3.readthedocs.io/en/stable/_modules/volatility3/plugins/windows/dumpfiles.html)

### Step 8: Registry Analysis

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE hivelist
vol.py -f mem.raw --profile=PROFILE printkey -K "Software\Microsoft\Windows\CurrentVersion\Run"
vol.py -f mem.raw --profile=PROFILE userassist    # program execution evidence

# Vol3
vol -f mem.raw windows.registry.hivelist
vol -f mem.raw windows.registry.printkey --key "Software\Microsoft\Windows\CurrentVersion\Run"
```

### Step 9: Command History

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE cmdscan       # cmd.exe history
vol.py -f mem.raw --profile=PROFILE consoles       # full console output

# Vol3
vol -f mem.raw windows.cmdline  # process launch arguments
vol -f mem.raw windows.cmdscan.CmdScan  # console history on supported builds
```

### Step 10: Timeline Generation

```bash
# Vol2
vol.py -f mem.raw --profile=PROFILE timeliner --output=body --output-file=timeline.body
mactime -b timeline.body -d > timeline.csv

# Vol3
vol -f mem.raw timeliner.Timeliner
```

---

