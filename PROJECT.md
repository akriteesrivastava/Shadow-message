# Shadow Message — Complete Project Reference

---

## Table of Contents

1. [Resume Bullet Points](#1-resume-bullet-points)
2. [Interview Preparation](#2-interview-preparation)
3. [Complete Project Description](#3-complete-project-description)
4. [Beginner-Friendly App Flowchart](#4-beginner-friendly-app-flowchart)
5. [Detailed Technical Analysis](#5-detailed-technical-analysis)

---

## 1. Resume Bullet Points

> Copy-paste ready for your CV / LinkedIn / internship application.

- Designed and implemented a **steganography-based data masking tool** for hidden communication inside images using Python.
- Applied **Least Significant Bit (LSB)** technique to embed UTF-8 encoded secret messages directly into image pixel data without perceptible visual change.
- Built a **Tkinter desktop GUI** with separate Encode and Decode tabs, a live 200-character counter, and real-time image capacity indicator.
- Enforced **lossless PNG output** to prevent hidden data corruption caused by JPEG compression artifacts.
- Implemented a **32-bit binary length header** ahead of the message payload to enable accurate and reliable message extraction during decoding.
- Handled edge cases including oversized messages, unsupported formats, corrupt payloads, and missing messages with user-friendly error feedback.

---

## 2. Interview Preparation

### Q1 — What is steganography? How is it different from encryption?

**Steganography** hides the *existence* of a message. The secret data is embedded inside a harmless-looking cover file (in this case, an image). A third party sees only a normal image — they do not even know a message is present.

**Encryption** hides the *content* of a message. The message exists visibly (as ciphertext) but cannot be read without the key.

This project uses steganography. The two techniques can also be combined: encrypt first, then hide the ciphertext inside an image.

---

### Q2 — Explain the Least Significant Bit technique.

Every pixel in an RGB image has three channels: Red, Green, Blue. Each channel is stored as an 8-bit integer (0–255).

The **last bit** (bit position 0) of each channel contributes only ±1 to the colour value. That change is invisible to the human eye.

Example — hiding bit `1` in the Red channel of pixel value `200`:

```
200 in binary  →  1 1 0 0 1 0 0 0
                              ↑
                     This bit is replaced

Replace LSB with 1 → 1 1 0 0 1 0 0 1  =  201
```

The colour barely changes (200 vs 201 out of 255) but one bit of secret data is now stored.

With 3 channels per pixel you get **3 hidden bits per pixel**, one inside R, one inside G, one inside B.

---

### Q3 — How does your implementation encode the message?

1. Convert the message string to **UTF-8 bytes**.
2. Record the byte count as a **32-bit binary number** (the header).
3. Concatenate: `header bits + message bits` to form a full `bit_stream`.
4. Iterate over every pixel and, for each RGB channel, replace its LSB with the next bit from `bit_stream`.
5. Stop writing once all bits are placed; remaining pixels are untouched.
6. Save the result as **PNG** (lossless) so the LSBs are preserved exactly.

---

### Q4 — How does decoding work?

1. Read every pixel's RGB channels from the image.
2. Extract the **LSB of each channel** and collect all bits into a list.
3. Read the first **32 bits** → convert to integer → this is `payload_length` (number of bytes).
4. Read the next `payload_length × 8` bits.
5. Group into 8-bit bytes and decode as **UTF-8**.
6. If `payload_length == 0` or the bits cannot decode to valid UTF-8, return **"No secret message found."**

---

### Q5 — Why must the output always be PNG and not JPEG?

JPEG is a **lossy** compression format. When saving, it discards small, imperceptible changes to reduce file size. Those "small changes" are exactly the LSB values where the secret message is stored — JPEG would overwrite them, destroying the hidden data completely.

PNG is **lossless** — every pixel value is stored exactly as written, so the LSBs survive intact.

---

### Q6 — What is the capacity of an image?

$$
\text{Available bytes} = \left\lfloor \frac{(width \times height \times 3) - 32}{8} \right\rfloor
$$

- `width × height` = total pixels  
- `× 3` = 3 usable bits (one per RGB channel per pixel)  
- `- 32` = bits consumed by the 32-bit length header  
- `÷ 8` = convert bits to bytes  

Example: a **259 × 194** image (the bundled `images.jpg`):

```
259 × 194 × 3 = 150,834 total bits
150,834 − 32  = 150,802 payload bits
150,802 ÷ 8   = 18,850 bytes ≈ 18 KB of text
```

The 200-character limit in the UI is a deliberate user-experience constraint — well within what even a small image can hold.

---

### Q7 — What are the limitations of LSB steganography?

| Limitation | Detail |
|---|---|
| Fragile to re-saving as JPEG | Any lossy re-compression destroys the hidden data |
| Detectable by steganalysis | Statistical tools can detect LSB patterns (chi-square test, RS analysis) |
| No encryption | The hidden text is plain UTF-8 — readable by anyone who knows LSB is used |
| Capacity scales with image size | A tiny thumbnail holds very little |
| No password protection | This implementation does not require a key to decode |

---

### Q8 — How would you improve this project?

- Add **AES encryption** before embedding so the message is unreadable even if extracted.
- Use a **password-derived seed** to scatter bits pseudo-randomly across the image instead of sequentially (makes steganalysis harder).
- Support **audio and video** as cover files, not just images.
- Add a **checksumming/CRC** step to detect accidental corruption.

---

## 3. Complete Project Description

### Overview

Shadow Message is a Python desktop application that implements **image steganography** — the science of hiding information inside another file. It embeds a secret UTF-8 text message (up to 200 characters) into the pixels of a JPG, JPEG, or PNG image and provides a matching decoder to extract the message later. The image looks visually identical before and after encoding.

### Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Image processing | Pillow 12 |
| GUI framework | Tkinter (stdlib) |
| Virtual environment | venv |
| Output format | PNG (lossless) |

### File Structure

```
Project_3_Shadow_message/
├── app.py             # Tkinter desktop UI
├── shadow_message.py  # Core LSB steganography engine
├── images.jpg         # Sample cover image
├── requirements.txt   # Pillow dependency
├── README.md          # Quick-start guide
├── PROJECT.md         # This file — full reference
└── .venv/             # Project-scoped virtual environment
```

### Core Module — `shadow_message.py`

| Function | Purpose |
|---|---|
| `calculate_capacity(path)` | Returns how many bytes the image can hold |
| `encode_message(input, output, message)` | Embeds text into image pixels, saves as PNG |
| `decode_message(path)` | Extracts hidden text from image pixels |
| `_image_to_rgb(image)` | Normalises RGBA/palette images to RGB |
| `_normalize_output_path(path)` | Forces `.png` extension on output |

### UI Module — `app.py`

Two-tab Tkinter window:

**Encode tab**
- Browse for a JPG/JPEG/PNG image (pre-loaded with `images.jpg` on startup)
- Live character counter (0 / 200) — typing beyond 200 chars is blocked
- Live capacity display (bytes available vs bytes used)
- "Encode message" button → saves result as `<name>.png` in the same folder

**Decode tab**
- Browse for any PNG image
- "Decode message" button → shows secret text or "No secret message found."
- "Copy text" button → copies decoded message to clipboard

---

## 4. Beginner-Friendly App Flowchart

### ENCODE — Hiding a message

```
START
  │
  ▼
Open Shadow Message app
  │
  ▼
[Encode tab is open]
  │
  ▼
Click "Browse" → select image.jpg / image.png
  │
  ├─── Not JPG/JPEG/PNG? ──► Show error "Invalid file" ──► STOP
  │
  ▼
Image loads, capacity label updates
e.g. "Capacity: 18850 bytes | Current message: 0 bytes"
  │
  ▼
Type secret message in the text box
  │
  ├─── More than 200 chars? ──► Extra chars blocked automatically
  │
  ▼
Click "Encode message"
  │
  ├─── Text box empty? ──────► Show error "Empty message" ──► STOP
  │
  ▼
shadow_message.py runs:
  │
  ├─ Convert message to UTF-8 bytes
  ├─ Build 32-bit length header
  ├─ Combine header + message bits into one bit_stream
  ├─ For each pixel:
  │    ├─ Take Red channel   → replace its last bit with next bit from stream
  │    ├─ Take Green channel → replace its last bit with next bit from stream
  │    └─ Take Blue channel  → replace its last bit with next bit from stream
  └─ Save modified pixels as PNG (same filename, .png extension)
  │
  ▼
Success dialog: "Secret message stored in image pixels. Saved as: image.png"
  │
  ▼
END — image looks identical, message is hidden inside
```

---

### DECODE — Revealing a message

```
START
  │
  ▼
Click "Decode" tab
  │
  ▼
Click "Browse" → select the encoded image.png
  │
  ├─── Not JPG/JPEG/PNG? ──► Show error "Invalid file" ──► STOP
  │
  ▼
Click "Decode message"
  │
  ▼
shadow_message.py runs:
  │
  ├─ Read every pixel's R, G, B channels
  ├─ Extract the last bit (LSB) of each channel
  ├─ Collect all LSBs into a list of bits
  │
  ├─ Read first 32 bits → convert to integer → payload_length
  │
  ├─── payload_length == 0? ──► "No secret message found." ──► STOP
  │
  ├─ Read next (payload_length × 8) bits
  ├─ Group into bytes
  └─ Decode bytes as UTF-8 text
  │
  ├─── UTF-8 decode fails? ──► "No secret message found." ──► STOP
  │
  ▼
Decoded message appears in the output box
  │
  ▼
Optional: click "Copy text" to copy to clipboard
  │
  ▼
END
```

---

## 5. Detailed Technical Analysis

### Binary bit-stream construction

Given message `"Hi"`:

```
H  = 0x48 = 01001000
i  = 0x69 = 01101001

payload_length = 2  →  00000000 00000000 00000000 00000010  (32-bit header)

Full bit_stream:
00000000 00000000 00000000 00000010   ← header (length = 2)
01001000                              ← 'H'
01101001                              ← 'i'

Total: 32 + 8 + 8 = 48 bits
Pixels needed: ceil(48 / 3) = 16 pixels
```

### LSB write operation (per channel)

```python
# Clear the LSB, then set it to the desired bit
channel_value = (channel_value & ~1) | bit

# Example: channel = 200 (11001000), bit = 1
200 & ~1  →  200 & 0b11111110  →  0b11001000  →  200
200 | 1   →  0b11001001        →  201
```

The maximum colour shift is **±1** out of 255, which is **0.4%** — completely invisible.

### Why 32 bits for the header?

A 32-bit unsigned integer can hold values from `0` to `4,294,967,295`. That means messages up to **4 GB** of UTF-8 text can theoretically be described by the header. In practice the image size is the real limit.

A simpler approach — a null-terminator byte `\x00` as a sentinel — was intentionally avoided because:
- It fails if the message itself contains null bytes.
- It requires scanning all bits to find the end instead of reading a fixed header.

### Image mode normalisation

Pillow can open images in many modes: `RGB`, `RGBA`, `L` (greyscale), `P` (palette), `CMYK`, etc. The `_image_to_rgb()` helper normalises everything to `RGB` before processing so the channel logic is always consistent (3 channels, 8 bits each).

RGBA images are preserved as-is because they already have the expected `RGB` channels accessible at positions `[0]`, `[1]`, `[2]`; the alpha channel at `[3]` is not touched.

### Why encoding a JPG produces a PNG with the same stem

When a user selects `photo.jpg`, the engine saves as `photo.png`. This is by design:

1. Reading `photo.jpg` — fine, Pillow decodes it to raw pixel data.
2. Modifying LSBs — done entirely in memory on the raw pixel array.
3. Saving as `photo.jpg` — **not done**, JPEG re-compression would corrupt the LSBs.
4. Saving as `photo.png` — lossless, every LSB is preserved exactly.

The user ends up with `photo.png` sitting alongside `photo.jpg`. The PNG is the encoded carrier; the original JPEG is untouched.

### Error states and their handling

| Scenario | Where caught | User sees |
|---|---|---|
| No image selected | `_encode` / `_decode` in `app.py` | Error dialog |
| Non JPG/JPEG/PNG file chosen | `_encode` / `_decode` in `app.py` | Error dialog |
| Empty message | `_encode` in `app.py` | Error dialog |
| Message > 200 chars | `message_text` bind + `_encode` | Chars blocked; error dialog |
| Message too large for image | `encode_message` in `shadow_message.py` | Error dialog with capacity info |
| Image has no hidden message | `decode_message` raises `SteganographyError` | "No secret message found." in output box |
| Corrupt / partial payload | `decode_message` raises `SteganographyError` | "No secret message found." in output box |
| Invalid UTF-8 in payload | `UnicodeDecodeError` caught | "No secret message found." in output box |

---

*Document version: 1.0.0 · Last updated: 28 March 2026*
