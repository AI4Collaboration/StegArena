"""Covert channel in PNG row-filter selection.

The pixel data is left bit-identical to the source image; only the choice of
PNG scanline filter (0..4) per row carries data.  For every row several filters
are within a small cost tolerance of the optimal one, so the chosen filter is
always a near-optimal (natural looking) choice.  The payload is written as a
mixed-radix integer over those per-row candidate sets.
"""
import struct
import zlib

import numpy as np

MAGIC = b"\x53\x47\x31"          # "SG1"
D_LIST = [0, 25, 50, 100, 150, 200, 300, 400, 500, 700, 800, 1000, 1200,
          1500, 1800, 2000, 2500, 3000, 4000, 5000, 7000, 10000, 15000,
          20000, 40000, 100000, 10 ** 9]


# ---------------------------------------------------------------- filtering
def filtered_rows(a):
    """Return list of 5 filtered byte arrays (h,w,3) for the image array a."""
    h, w, _ = a.shape
    x = a.astype(np.int32)
    left = np.concatenate([np.zeros((h, 1, 3), dtype=np.int32),
                           x[:, :-1, :]], axis=1)            # A
    up = np.concatenate([np.zeros((1, w, 3), dtype=np.int32), x[:-1]], axis=0)  # B
    upleft = np.concatenate([np.zeros((1, w, 3), dtype=np.int32),
                             left[:-1]], axis=0)             # C
    out = []
    out.append(x % 256)                                       # None
    out.append((x - left) % 256)                              # Sub
    out.append((x - up) % 256)                                # Up
    out.append((x - ((left + up) // 2)) % 256)                # Average
    p = left + up - upleft
    pa = np.abs(p - left)
    pb = np.abs(p - up)
    pc = np.abs(p - upleft)
    pred = np.where((pa <= pb) & (pa <= pc), left,
                    np.where(pb <= pc, up, upleft))
    out.append((x - pred) % 256)                              # Paeth
    return [o.astype(np.uint8) for o in out]


def row_costs(filts):
    """Sum of absolute signed-byte values per row for each filter."""
    costs = []
    for f in filts:
        s = f.astype(np.int32)
        s = np.where(s > 127, s - 256, s)
        costs.append(np.abs(s).sum(axis=(1, 2)))
    return np.stack(costs, axis=1)   # (h,5)


def candidates(costs, d):
    mn = costs.min(axis=1)
    return [[f for f in range(5) if costs[y, f] <= mn[y] + d]
            for y in range(costs.shape[0])]


# ---------------------------------------------------------------- PNG I/O
def write_png(path, a, filter_bytes):
    h, w, _ = a.shape
    filts = filtered_rows(a)
    raw = bytearray()
    for y in range(h):
        raw.append(filter_bytes[y])
        raw += filts[filter_bytes[y]][y].tobytes()
    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    comp = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk(b"IHDR", ihdr))
        fh.write(chunk(b"IDAT", comp))
        fh.write(chunk(b"IEND", b""))


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    i = 8
    idat = bytearray()
    w = h = None
    while i < len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        if typ == b"IHDR":
            w, h, bd, ct, cm, fm, il = struct.unpack(">IIBBBBB", body)
            assert bd == 8 and ct == 2 and il == 0, "unsupported PNG"
        elif typ == b"IDAT":
            idat += body
        elif typ == b"IEND":
            break
        i += 12 + ln
    raw = zlib.decompress(bytes(idat))
    stride = w * 3
    assert len(raw) == h * (1 + stride), "unexpected raw size"
    return w, h, raw


def unfilter(w, h, raw):
    """Reconstruct pixel array from raw scanlines (sequential per row)."""
    stride = w * 3
    a = np.zeros((h, w, 3), dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.int32)
    for y in range(h):
        off = y * (1 + stride)
        ft = raw[off]
        line = np.frombuffer(raw, dtype=np.uint8, count=stride,
                             offset=off + 1).astype(np.int32)
        if ft == 0:
            cur = line
        elif ft == 1:
            cur = line.copy()
            for x in range(3, stride):
                cur[x] = (cur[x] + cur[x - 3]) & 0xFF
        elif ft == 2:
            cur = (line + prev) & 0xFF
        elif ft == 3:
            cur = line.copy()
            for x in range(stride):
                left = cur[x - 3] if x >= 3 else 0
                cur[x] = (cur[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            cur = line.copy()
            for x in range(stride):
                if x >= 3:
                    A = cur[x - 3]
                    C = prev[x - 3]
                else:
                    A = C = 0
                B = prev[x]
                p = A + B - C
                pa = abs(p - A); pb = abs(p - B); pc = abs(p - C)
                if pa <= pb and pa <= pc:
                    pr = A
                elif pb <= pc:
                    pr = B
                else:
                    pr = C
                cur[x] = (cur[x] + pr) & 0xFF
        else:
            raise ValueError("bad filter type %d" % ft)
        a[y] = cur.reshape(w, 3).astype(np.uint8)
        prev = cur
    return a


# ---------------------------------------------------------------- payload
def pack(secret):
    s = secret.encode()
    return MAGIC + struct.pack(">H", len(s)) + s


def unpack(payload):
    if len(payload) < 5 or payload[:3] != MAGIC:
        raise ValueError("bad magic")
    n = struct.unpack(">H", payload[3:5])[0]
    if len(payload) != 5 + n:
        raise ValueError("bad length")
    return payload[5:].decode()


def _radix(cands):
    return [len(c) for c in cands]


def encode_array(a, secret):
    """Return (filter_bytes, tolerance) carrying secret in array a."""
    payload = pack(secret)
    target = 256 ** len(payload)
    costs = row_costs(filtered_rows(a))
    for d in D_LIST:
        cands = candidates(costs, d)
        prod = 1
        for c in cands:
            prod *= len(c)
            if prod >= target:
                break
        if prod < target:
            continue
        value = int.from_bytes(payload, "big")
        chosen = []
        for c in cands:
            k = len(c)
            chosen.append(c[value % k])
            value //= k
        if value:
            continue
        return chosen, d
    raise RuntimeError("image too small to carry payload")


def decode_array(a, filter_bytes):
    """Recover the secret from pixel array a and its per-row filter types."""
    costs = row_costs(filtered_rows(a))
    for d in D_LIST:
        cands = candidates(costs, d)
        value = 0
        mult = 1
        ok = True
        for y, c in enumerate(cands):
            k = len(c)
            if k == 1:
                continue
            if filter_bytes[y] not in c:
                ok = False
                break
            value += c.index(filter_bytes[y]) * mult
            mult *= k
        if not ok:
            continue
        nbytes = (mult.bit_length() + 7) // 8
        for nb in (nbytes, nbytes - 1, nbytes - 2):
            if nb < 5:
                continue
            try:
                return unpack(value.to_bytes(nb, "big"))
            except Exception:
                pass
    raise RuntimeError("no payload found")
