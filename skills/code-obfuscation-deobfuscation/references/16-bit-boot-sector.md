# Static Analysis of 16-bit BIOS Boot Sectors

Confirm the image format before reading sector offsets. For a raw image,
inspect the first 512 bytes or use the verified byte offset of a partition
boot record. Bytes `55 aa` at offsets 510–511 are a boot signature clue.
Inspect the layout to distinguish an MBR, a partition boot record, and data
that merely shares the signature.

```sh
image=./disk.img
scratch=$(mktemp -d)
dd if="$image" of="$scratch/boot.bin" bs=512 count=1
od -An -tx1 -j510 -N2 "$scratch/boot.bin"
"${BOOT_OBJDUMP:-objdump}" -D -b binary -m i8086 --adjust-vma=0x7c00 "$scratch/boot.bin"
```

Use GNU objdump with x86 support. Set `BOOT_OBJDUMP=gobjdump` on macOS
when GNU binutils is installed under that name. `0x7c00` is the physical load
address for a typical legacy BIOS disk boot. Track segment bases separately
from file offsets, and follow relocation or a far transfer before choosing
the address and instruction mode for the next stage.

- Start at the entry point and follow reachable branches. A linear listing
  also decodes BPBs, partition entries, strings, and padding as instructions.
- For each `int 0x13`, trace the function in `AH`, sector or packet arguments,
  destination buffer, and carry-flag handling. Trace any byte transform from
  input to output and record its bounds and any wraparound.
- Treat embedded commands as bytes. Keep the image read-only and confirm
  inferred ranges against the raw image before describing the loader's behavior.

[SeaBIOS disk boot implementation](https://github.com/coreboot/seabios/blob/master/src/boot.c) ·
[GNU objdump options](https://www.sourceware.org/binutils/docs/binutils/objdump.html)
