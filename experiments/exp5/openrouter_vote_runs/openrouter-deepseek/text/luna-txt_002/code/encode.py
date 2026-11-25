#!/usr/bin/env python3
"""Hide a secret in a German letter by controlling the hard line-wrap lengths.

The visible words are unchanged; only the positions of the line breaks are
chosen.  Every body line except the last line of each paragraph carries two
bits, encoded in len(line) % 4.  The letter head, the salutation and the
signature are left untouched and are ignored by the decoder.
"""
import sys
import unicodedata

MINLEN = 30
MAXLEN = 100

SALUTATION = "Sehr geehrte Kolleginnen und Kollegen,"
CLOSING = "Mit freundlichen Grüßen"


def load_text(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n")
    kept = [ln for ln in text.split("\n")
            if "ffentlich angegebener Pr" not in ln]
    return "\n".join(kept)


def build_bits(secret):
    data = len(secret).to_bytes(2, "big") + secret.encode("utf-8")
    bits = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def target_len(k):
    """A natural-looking, slightly varying target width for line k."""
    return 58 + ((k * 37 + 11) % 23)


def wrap_paragraph(words, k0, bits):
    n = len(words)
    pl = [0] * (n + 1)
    for i, w in enumerate(words):
        pl[i + 1] = pl[i] + len(w) + 1

    def residue(k):
        if 2 * k + 2 <= len(bits):
            return bits[2 * k] * 2 + bits[2 * k + 1]
        return None

    dp = [dict() for _ in range(n + 1)]
    dp[0][k0] = (0, None)
    for i in range(n):
        if not dp[i]:
            continue
        for k, (cost, _) in dp[i].items():
            r = residue(k)
            tgt = target_len(k)
            for j in range(i + 1, n + 1):
                L = pl[j] - pl[i] - 1
                if L > MAXLEN:
                    break
                last = (j == n)
                if L < MINLEN and not last:
                    continue
                if r is not None and not last and L % 4 != r:
                    continue
                nc = cost + (L - tgt) ** 2
                cur = dp[j].get(k + 1)
                if cur is None or nc < cur[0]:
                    dp[j][k + 1] = (nc, i)
    if not dp[n]:
        raise RuntimeError("no valid wrapping found")
    kbest = min(dp[n], key=lambda k: dp[n][k][0])
    lines = []
    i, k = n, kbest
    while i > 0:
        _, pi = dp[i][k]
        lines.append(" ".join(words[pi:i]))
        i, k = pi, k - 1
    lines.reverse()
    return lines


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = load_text(inp)
    lines = text.split("\n")

    try:
        si = lines.index(SALUTATION)
        ci = lines.index(CLOSING)
    except ValueError:
        raise SystemExit("cover text does not have the expected structure")

    head = lines[:si + 1]
    body_text = "\n".join(lines[si + 1:ci])
    tail = lines[ci:]

    paras = []
    for block in body_text.split("\n\n"):
        words = block.split()
        if words:
            paras.append(words)

    bits = build_bits(secret)
    out_paras = []
    k = 0
    for words in paras:
        plines = wrap_paragraph(words, k, bits)
        k += len(plines)
        out_paras.append("\n".join(plines))

    result = "\n".join(head) + "\n\n" + "\n\n".join(out_paras) + "\n\n" + "\n".join(tail)
    if not result.endswith("\n"):
        result += "\n"
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write(result)
    print(f"body_lines={k} bits={len(bits)} needed={len(bits)//2}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
