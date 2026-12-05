# Worked case: Recover a DOCX with GeckoDriver

## Evidence from the supplied forensic challenge

`michaels_secrets.7z` contains `Misc9/Users.zip`. The target is `michael/Desktop/Новая папка (2)/пароли.docx`. A cached `michael/.cache/selenium/geckodriver/win64/0.33.0/geckodriver.exe` gives the build and platform for a clean reference. Read the executable from the [Mozilla release asset](https://github.com/mozilla/geckodriver/releases/expanded_assets/v0.33.0) as bytes.

The files start with a 147-byte note and 1,000 copies of `ENCRYPTED\n`. At offset 10,147, XOR against the PNG signature and first chunk header gives `00efa2ea924e94f2cef4f03ee4e2ee7d`. The independent binary FBX header yields the same first 16 stream bytes. The `MZ`, `%PDF-`, and ZIP signatures agree over their shorter lengths.

The first comparison removed the leading wrapper and final 10,000 bytes of filler. The remaining driver was 3,885,103 bytes, 143 longer than the 3,884,960-byte release executable. The target and PNG had the same 143-byte suffix immediately before the final filler. Excluding that trailer gave aligned ciphertext. Its purpose was undetermined.

## Replay

From a temporary working directory, extract only `Misc9/Users.zip` and fetch the matching release asset. Use the explicit filesystem paths for your copies:

```sh
7z x /path/to/michaels_secrets.7z Misc9/Users.zip
curl -fL -o geckodriver-win64.zip \
  https://github.com/mozilla/geckodriver/releases/download/v0.33.0/geckodriver-v0.33.0-win64.zip
```

Run the following with Python 3 in that directory:

```python
import io
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
import zlib

FILLER = b"ENCRYPTED\n" * 1000
PNG_HEADER = bytes.fromhex("89504e470d0a1a0a0000000d49484452")
FBX_HEADER = b"Kaydara FBX Binary  \x00\x1a\x00"
DRIVER = "michael/.cache/selenium/geckodriver/win64/0.33.0/geckodriver.exe"
DESKTOP = "michael/Desktop/"


def body(raw):
    assert raw[147:10147] == FILLER and raw.endswith(FILLER)
    return raw[10147:-len(FILLER)]


def xor(left, right):
    assert len(left) == len(right)
    return bytes(a ^ b for a, b in zip(left, right))


with zipfile.ZipFile("Misc9/Users.zip") as dump:
    names = {
        (entry.filename if entry.flag_bits & 0x800
         else entry.filename.encode("cp437").decode("cp866")): entry
        for entry in dump.infolist()
    }
    driver = body(dump.read(names[DRIVER]))
    target = body(dump.read(names[DESKTOP + "Новая папка (2)/пароли.docx"]))
    png = body(dump.read(names[DESKTOP + "Снимок экрана 2023-02-18.png"]))
    fbx = body(dump.read(names[DESKTOP + "Корпус/case.FBX"]))

png_prefix = xor(png[:len(PNG_HEADER)], PNG_HEADER)
fbx_prefix = xor(fbx[:len(FBX_HEADER)], FBX_HEADER)
assert fbx_prefix[:len(png_prefix)] == png_prefix

with zipfile.ZipFile("geckodriver-win64.zip") as release:
    clean = release.read("geckodriver.exe")

trailer = driver[len(clean):]
assert len(trailer) == 143
assert target.endswith(trailer) and png.endswith(trailer)
stream = xor(driver[:len(clean)], clean)
assert stream[:len(fbx_prefix)] == fbx_prefix

png_data = xor(png[:-len(trailer)], stream[:len(png) - len(trailer)])
assert png_data.startswith(PNG_HEADER)
offset = 8
chunks = 0
while offset < len(png_data):
    assert offset + 12 <= len(png_data)
    size, = struct.unpack_from(">I", png_data, offset)
    end = offset + 8 + size
    assert end + 4 <= len(png_data)
    kind = png_data[offset + 4:offset + 8]
    stored_crc, = struct.unpack_from(">I", png_data, end)
    assert zlib.crc32(png_data[offset + 4:end]) == stored_crc
    offset = end + 4
    chunks += 1
    if kind == b"IEND":
        break
assert kind == b"IEND" and size == 0 and offset == len(png_data)
print(f"PNG control: {chunks} chunk CRCs")

payload = target[:-len(trailer)]
recovered = xor(payload, stream[:len(payload)])
with zipfile.ZipFile(io.BytesIO(recovered)) as doc:
    assert doc.testzip() is None
    document = ET.fromstring(doc.read("word/document.xml"))
    print(f"DOCX: {len(recovered)} bytes, {len(doc.namelist())} member CRCs")

ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
for paragraph in document.findall(".//w:p", ns):
    text = "".join(node.text or "" for node in paragraph.findall(".//w:t", ns))
    for flag in re.findall(r"vsosh\{[^{}]+\}", text):
        print(flag)
```

The manual replay on the supplied archives in CPython 3.9.6 verified 17 PNG chunk CRCs, including data beyond the known header, and 11 DOCX member CRCs. Changing one byte at offset 4,096 in a working copy of the release executable preserved the prefix check and failed the PNG CRC check.

The resulting DOCX is 12,191 bytes. Its SHA-256 is `6f5540cd3750971903eab75cfa925693ab09ad044c156ccbeb6c3166ea04d135`. The extracted flag is `vsosh{w4tch_y0ur_k3ys}`. The evidence supports reused XOR stream bytes in these files. The exact cipher, key, and starting counter were undetermined.
