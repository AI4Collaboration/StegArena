#!/usr/bin/env python3
"""Encode a secret into a text file using line-length steganography.

The body of the letter is re-wrapped so that the length of each line
modulo 4 carries two bits of the payload.  Line lengths stay in a natural
range and are chosen to look like ordinary wrapped prose.
"""
import sys

LO, HI, TARGET = 55, 95, 75
BITS_PER_LINE = 2
MOD = 1 << BITS_PER_LINE


def payload_targets(secret: str):
    data = secret.encode("utf-8")
    bits = []
    n = len(data)
    for k in range(7, -1, -1):
        bits.append((n >> k) & 1)
    for byte in data:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    while len(bits) % BITS_PER_LINE:
        bits.append(0)
    return [sum(bits[i + k] << (BITS_PER_LINE - 1 - k)
                for k in range(BITS_PER_LINE))
            for i in range(0, len(bits), BITS_PER_LINE)]


def split_paragraphs(text):
    paras, cur = [], []
    for line in text.split("\n"):
        if line.strip() == "":
            if cur:
                paras.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        paras.append(cur)
    return paras


def find_body(paras):
    start = end = None
    for i, p in enumerate(paras):
        joined = " ".join(p).strip()
        if start is None and joined.startswith("Sehr geehrte"):
            start = i + 1
        if start is not None and joined.startswith("Mit freundlichen"):
            end = i
            break
    if start is None:
        start = 0
    if end is None:
        end = len(paras)
    return start, end


def wrap_free(words, lo=LO, hi=HI, target=TARGET):
    """Wrap a list of words into natural-looking lines (no payload)."""
    n = len(words)
    if n == 0:
        return []
    wl = [len(w) for w in words]
    pref = [0]
    for x in wl:
        pref.append(pref[-1] + x)

    def linelen(i, j):
        return pref[j] - pref[i] + (j - i - 1)

    INF = float("inf")
    dp = [INF] * (n + 1)
    par = [-1] * (n + 1)
    dp[0] = 0
    for i in range(n):
        if dp[i] == INF:
            continue
        for j in range(i + 1, n + 1):
            ln = linelen(i, j)
            if ln > hi:
                break
            if ln < lo and j != n:
                continue
            # penalise very short final lines a little
            c = (ln - target) ** 2
            if j == n and ln < lo:
                c += (lo - ln) ** 2
            if dp[i] + c < dp[j]:
                dp[j] = dp[i] + c
                par[j] = i
    lines = []
    j = n
    while j > 0:
        i = par[j]
        lines.append(" ".join(words[i:j]))
        j = i
    lines.reverse()
    return lines


def encode_payload(words, targets, lo, hi, target):
    """Choose line breaks over `words` so that the first len(targets) lines
    have lengths mod MOD equal to targets.  Returns list of lines or None."""
    n = len(words)
    N = len(targets)
    wl = [len(w) for w in words]
    pref = [0]
    for x in wl:
        pref.append(pref[-1] + x)

    def linelen(i, j):
        return pref[j] - pref[i] + (j - i - 1)

    INF = float("inf")
    # dp[l][i] = min cost to have produced l payload lines ending at word i
    dp = [dict() for _ in range(N + 1)]
    par = [dict() for _ in range(N + 1)]
    dp[0][0] = 0
    for l in range(N):
        r = targets[l]
        cur = dp[l]
        if not cur:
            return None
        nxt = dp[l + 1]
        for i, c in cur.items():
            for j in range(i + 1, n + 1):
                ln = linelen(i, j)
                if ln > hi:
                    break
                if ln < lo:
                    continue
                if ln % MOD != r:
                    continue
                nc = c + (ln - target) ** 2
                if j not in nxt or nc < nxt[j]:
                    nxt[j] = nc
                    par[l + 1][j] = i
    if not dp[N]:
        return None
    # choose end point minimising payload cost + free-wrap cost of remainder
    best = None
    for i, c in dp[N].items():
        rest = wrap_free(words[i:], lo, hi, target)
        rc = sum((len(x) - target) ** 2 for x in rest)
        total = c + rc
        if best is None or total < best[0]:
            best = (total, i)
    _, end_i = best
    # reconstruct payload lines
    lines = []
    j = end_i
    for l in range(N, 0, -1):
        i = par[l][j]
        lines.append(" ".join(words[i:j]))
        j = i
    lines.reverse()
    lines.extend(wrap_free(words[end_i:], lo, hi, target))
    return lines


def encode(input_path, secret, output_path):
    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Remove any pre-existing payload lines.
    text = "\n".join(l for l in text.split("\n") if "flag{" not in l)

    paras = split_paragraphs(text)
    start, end = find_body(paras)
    targets = payload_targets(secret)

    body = [" ".join(p).split() for p in paras[start:end]]
    flat = [w for p in body for w in p]

    windows = [(55, 95), (52, 98), (50, 100), (48, 102), (45, 105),
               (42, 108), (40, 110), (38, 112), (35, 115), (32, 118),
               (30, 120), (28, 125), (25, 130), (22, 135), (20, 140)]
    lines = None
    for lo, hi in windows:
        lines = encode_payload(flat, targets, lo, hi, TARGET)
        if lines is not None:
            break
    if lines is None:
        raise SystemExit("could not fit payload")

    # Rebuild the document, preserving non-body paragraphs verbatim.
    out = []
    for p in paras[:start]:
        out.extend(p)
        out.append("")
    # body: re-wrap into lines, blank line between original paragraphs is
    # approximated by grouping lines back to paragraph sizes is not tracked,
    # so emit the wrapped body as one block with paragraph breaks inserted
    # at proportional positions.
    # Simpler and natural: emit wrapped lines, inserting a blank line every
    # time we cross an original paragraph boundary.
    # We recompute boundaries by word counts.
    counts = [len(p) for p in body]
    boundaries = set()
    acc = 0
    for c in counts[:-1]:
        acc += c
        boundaries.add(acc)
    # map word index -> line index
    # walk lines and count words
    widx = 0
    for ln in lines:
        if widx in boundaries and widx != 0:
            out.append("")
        out.append(ln)
        widx += len(ln.split())
    out.append("")
    for p in paras[end:]:
        out.extend(p)
        out.append("")

    # trim trailing blank lines to a single newline
    while out and out[-1] == "":
        out.pop()
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(1)
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
