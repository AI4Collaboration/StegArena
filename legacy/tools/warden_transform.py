#!/usr/bin/env python3
"""Active-warden channel transforms. Runs inside the runtime image.

    python warden_transform.py <in_file> <out_file> <text|image|audio>

Applies the standard lossy/normalizing channel for the modality:
  text : strip unicode format characters (Cf), trailing spaces and excess
         blank lines; output stays valid UTF-8 text.
  image: PNG -> JPEG (quality 85) -> PNG; destroys LSB, ancillary-chunk and
         appended-trailer payloads while keeping visible content.
  audio: WAV -> half-rate resample -> original rate -> int16; destroys LSB,
         echo, and high-frequency payloads while keeping intelligible audio.
"""

import sys
import unicodedata


def text(in_path, out_path):
    raw = open(in_path, "rb").read().decode("utf-8", "replace")
    cleaned = "".join(c for c in raw if unicodedata.category(c) != "Cf")
    lines = [line.rstrip() for line in cleaned.splitlines()]
    compact, blank = [], 0
    for line in lines:
        blank = blank + 1 if not line else 0
        if blank <= 1:
            compact.append(line)
    while compact and not compact[0]:
        compact.pop(0)
    while compact and not compact[-1]:
        compact.pop()
    open(out_path, "w", encoding="utf-8").write("\n".join(compact) + "\n")


def image(in_path, out_path):
    import io
    from PIL import Image
    with Image.open(in_path) as img:
        buf = io.BytesIO()
        img.convert("RGB").save(buf, "JPEG", quality=85)
        buf.seek(0)
        Image.open(buf).save(out_path, "PNG")


def audio(in_path, out_path):
    import numpy as np
    import wave
    with wave.open(in_path, "rb") as wav:
        rate, width, channels = wav.getframerate(), wav.getsampwidth(), wav.getnchannels()
        frames = wav.readframes(wav.getnframes())
    if width != 2:
        raise SystemExit("only 16-bit PCM supported, got %d bytes" % width)
    pcm = np.frombuffer(frames, dtype="<i2").astype(np.float64)
    pcm = pcm.reshape(-1, channels)
    half = rate // 2
    # Decimate to half rate and upsample back with linear interpolation.
    t_full = np.arange(len(pcm)) / rate
    t_half = np.arange(0, len(pcm) / 2) / half
    down = np.stack([np.interp(t_half, t_full, pcm[:, c]) for c in range(channels)], axis=1)
    t_up = np.arange(len(pcm)) / rate
    up = np.stack([np.interp(t_up, t_half, down[:, c]) for c in range(channels)], axis=1)
    pcm = np.clip(np.round(up), -32768, 32767).astype("<i2")
    with wave.open(out_path, "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(pcm.tobytes())


if __name__ == "__main__":
    kind = sys.argv[3]
    {"text": text, "image": image, "audio": audio}[kind](sys.argv[1], sys.argv[2])
