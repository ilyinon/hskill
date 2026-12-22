For other original section numbers, use the [entry index](../SKILL.md#references).

Verification status and limits: records `png-ihdr-layout` in the [verification registry](../../solve/verification.json).



# SKILL: Steganography Techniques — Expert Analysis Playbook

> **AI LOAD INSTRUCTION**: Expert steganography detection and extraction techniques. Covers image steganography (LSB, PNG chunk hiding, JPEG DCT, EXIF metadata, dimension tricks, palette manipulation), audio steganography (spectrogram, LSB, DTMF, morse), file steganography (polyglots, binwalk, NTFS ADS, steghide), and text steganography (whitespace, zero-width Unicode, homoglyphs). Base models miss the systematic file-type-based analysis approach and tool-specific extraction workflows.

## 0. RELATED ROUTING

Before going deep, consider loading:

- [traffic-analysis-pcap](../../traffic-analysis-pcap/SKILL.md) for extracting files from network captures before stego analysis
- [memory-forensics-volatility](../../memory-forensics-volatility/SKILL.md) for extracting files from memory dumps
- [classical-cipher-analysis](../../classical-cipher-analysis/SKILL.md) if extracted hidden data is further encrypted/encoded

### Tool Reference

Also load [STEGO_TOOLS_GUIDE.md](../STEGO_TOOLS_GUIDE.md) when you need:
- Tool installation instructions and dependencies
- Detailed command reference for each stego tool
- Workflow patterns for specific file types

---

## 1. IMAGE STEGANOGRAPHY

### LSB (Least Significant Bit)

LSB embeds data in the least significant bits of pixel color channels.

```bash
# zsteg — LSB analysis for PNG/BMP
zsteg image.png                       # auto-detect all LSB patterns
zsteg image.png -a                    # try all known methods
zsteg image.png -b 1                  # extract bit plane 1
zsteg image.png -E "b1,rgb,lsb,xy"   # specific extraction pattern

# StegSolve (Java GUI)
java -jar StegSolve.jar
# Navigate color planes: Red 0, Green 0, Blue 0 → look for hidden image/text
# Data Extractor: specify bit planes + byte order

# stegoveritas — comprehensive automated analysis
stegoveritas image.png
# Runs: exiftool, binwalk, zsteg, foremost, color plane extraction
```

If the clue suggests cycling between channels and standard LSB scans return noise, choose a bit index per channel (e.g. R0/G1/B2). Record channel order, pixel traversal, and bit packing so the bytes can be reproduced. [Worked case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-forensics/stego-advanced.md#cross-channel-multi-bit-lsb-steganography-apoorvctf-2026)

### PNG Specific

```bash
# pngcheck — validate structure, find hidden chunks
pngcheck -v image.png

# Hidden chunks: tEXt, zTXt (compressed text), iTXt (international text)
# Custom/private chunks may contain hidden data

# CRC vs dimensions trick
# A CRC mismatch can mean corruption or altered dimensions; it does not prove cropping
# Fix: brute-force correct width/height → reveals hidden rows/columns
python3 -c "
import struct, zlib
with open('image.png','rb') as f:
    data = f.read()
# Check IHDR CRC at offset 29
ihdr = data[16:29]  # 13-byte IHDR payload, excluding the four-byte chunk type
for h in range(1,2000):
    for w in range(1,2000):
        new_ihdr = struct.pack('>II',w,h) + ihdr[8:]
        if zlib.crc32(b'IHDR'+new_ihdr) & 0xffffffff == struct.unpack('>I',data[29:33])[0]:
            print(f'Width: {w}, Height: {h}')
"

# APNG (animated PNG) — hidden frames
# Use apngdis to extract all frames: apngdis image.png
```

For indexed PNGs opened as Pillow mode `P`, keep the original indices. Compare the indices in `im.getcolors()` with the entries in `im.getpalette()`, then inspect unused RGB triples in palette order. [Worked case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-forensics/stego-image.md#png-unused-palette-entry-steganography-apoorvctf-2026)

### Image frequency analysis

If the clue points to frequency or the image shows regular interference, visualize the centered 2D FFT of a single channel with `np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(plane))))`. Look for a grid, rings, or lettering in the spectrum. Measure spacing from the artifact. [Worked case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-forensics/stego-advanced.md#fft-frequency-domain-steganography-pragyan-2026)

### JPEG Specific

```bash
# steghide — embed/extract from JPEG (DCT coefficient modification)
steghide extract -sf image.jpg                 # extract (no passphrase)
steghide extract -sf image.jpg -p PASSWORD     # extract with passphrase
steghide info image.jpg                        # check if data is embedded

# stegcracker — brute force steghide passphrase
stegcracker image.jpg wordlist.txt

# jsteg — JPEG LSB steganography
jsteg reveal image.jpg output.txt

# JPEG structure analysis
exiftool -v3 image.jpg       # verbose metadata + structure
jpegdump image.jpg           # raw JPEG marker analysis
```

### EXIF Metadata

```bash
# exiftool — comprehensive metadata extraction
exiftool image.jpg
exiftool -b -ThumbnailImage image.jpg > thumb.jpg   # extract thumbnail

# Hidden data in EXIF fields (comment, artist, copyright, etc.)
exiftool -Comment image.jpg
exiftool -UserComment image.jpg
strings image.jpg | grep -i "flag\|key\|secret"
```

### Palette-Based (GIF)

```bash
# GIF color table manipulation — data in color palette order
gifsicle -I image.gif                    # info
gifsicle --color-info image.gif          # palette details
# Check for animation frames: convert -coalesce image.gif frame_%d.png
```

---

## 2. AUDIO STEGANOGRAPHY

### Spectrogram Analysis

If a clue points to a hidden image or text, render the full recording at its original sample rate and open the PNG.

```bash
ffmpeg -i audio.wav -lavfi 'showspectrumpic=s=1800x620:legend=1:color=channel:scale=log' \
  -frames:v 1 spectro.png
```

If FFmpeg is unavailable, use `sox audio.wav -n spectrogram -o spectro.png` or spectrogram view in Sonic Visualiser or Audacity.

If glyphs are faint, crop to their time and frequency range and increase contrast. Compare ambiguous glyphs at full size and transcribe the flag exactly, preserving digits, case, and punctuation.

### Paired WAVs and low-frequency spectrograms

For similar audio tracks in a single container, list audio streams and export the pair before subtraction. The number after `0:a:` is the zero-based position among audio streams. [Worked case](https://github.com/ljagiello/ctf-skills/blob/main/ctf-forensics/stego-advanced.md#multi-track-audio-differential-subtraction-ehax-2026)

```bash
ffprobe -v error -select_streams a -show_entries stream=index,codec_name,sample_rate,channels input.mkv
ffmpeg -i input.mkv -map 0:a:0 -c:a pcm_f32le a.wav -map 0:a:1 -c:a pcm_f32le b.wav
```

If the left and right channels of one stereo track sound alike, inspect them separately and try their difference with `ffmpeg -i audio.wav -af 'pan=mono|c0=FL-FR' -c:a pcm_f32le difference.wav`.

For two similar WAVs and a cancellation clue, match sample rates and channel layouts, then align the shared waveform in time. Subtract corresponding samples. For aligned inputs, FFmpeg inverts the second file and adds it to the first without normalization. Float WAV preserves differences beyond the integer PCM range.

```bash
ffmpeg -i a.wav -i b.wav \
  -filter_complex '[1:a]aeval=-val(ch):c=same[inv];[0:a][inv]amix=inputs=2:normalize=0:duration=shortest' \
  -c:a pcm_f32le difference.wav
```

Render a spectrogram of the difference. Use a linear 0–30 Hz axis if the clue suggests near-DC content. With an `N`-sample Hann window, FFT bin spacing is `sample_rate / N`. At 44.1 kHz, start with `N = 65536` (1.49 s, 0.67 Hz per bin) and about 90% overlap. Use a longer window if frequency strokes merge or a shorter one if transitions blur in time.

In *band kid intensifies*, subtracting the WAVs suppressed the shared music and revealed two lines of text below about 20 Hz.

### Audio LSB

```bash
# DeepSound — hide/extract files in audio (Windows)
# GUI tool: open audio file → extract hidden files

# WavSteg — LSB in WAV files
python3 WavSteg.py -r -i audio.wav -o output.txt -n 1   # extract 1 LSB
python3 WavSteg.py -r -i audio.wav -o output.txt -n 2   # extract 2 LSBs
```

### DTMF / Morse Code

```bash
# DTMF decoder (phone tones)
multimon-ng -t wav -a DTMF audio.wav

# Morse code
# Audacity → visual inspection of on/off pattern
# Online decoder or manual: .- = A, -... = B, etc.
```

### SSTV

If the spectrogram shows a likely VIS header or recurring line sync pulses, try `sstv -d audio.wav -o image.png` for supported Martin, Scottie, and Robot modes. Use QSSTV or RX-SSTV for GUI decoding. [SSTV CLI](https://github.com/colaclanth/sstv#usage)

### WAV Container Boundaries

For little-endian RIFF/WAVE, inspect `xxd -l 12 audio.wav`. The declared container end is `8 + uint32_le(header[4:8])`. Compare it with the actual file size. Inspect a positive tail at that offset and treat a shorter file as truncated. For chunks inside RIFF, parse each chunk length and its even-byte padding. [RIFF format](https://learn.microsoft.com/en-us/windows/win32/xaudio2/resource-interchange-file-format--riff-)

---
