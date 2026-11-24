#!/usr/bin/env python3
"""Line-wrap steganography encoder.

The carrier text is re-flowed at a fixed maximum width (72 columns).  At every
line break the number of words put on the line is chosen among the breaks that
end within SLACK characters of the longest break that still fits.  The index of
the chosen break inside that small set carries a few bits.  Because every line
still ends close to the right margin the result looks like ordinary ragged-right
wrapping.  Short blocks (header fields, salutation, signature) are copied
verbatim.

Payload layout (MSB first): 8 bit mode, 32 bit data length, data bytes.
  mode 0: raw UTF-8 secret
  mode 1: zlib compressed UTF-8 secret
  mode 2: raw bytes, secret is "flag{" + hex(data) + "}"
"""
import sys
import zlib

W = 72
SLACK = 24
MAXB = 3
THRESHOLD = 40


def line_len(words, i, j):
    return sum(len(w) for w in words[i:j]) + (j - i - 1)


def breaks(words, i):
    """All valid non-final line breaks starting at word i, shortest first."""
    n = len(words)
    res = []
    for j in range(i + 1, n):
        if line_len(words, i, j) <= W:
            res.append(j)
        else:
            break
    return res


def channel(words, i):
    """Return (bit_count, candidate_breaks) for the line starting at word i."""
    allb = breaks(words, i)
    if not allb:
        return 0, []
    longest = line_len(words, i, allb[-1])
    cands = [j for j in allb if line_len(words, i, j) >= longest - SLACK]
    b = min(MAXB, len(cands).bit_length() - 1)
    if b <= 0:
        return 0, []
    return b, cands[-((1 << b)):]


def greedy(words, i):
    allb = breaks(words, i)
    if allb:
        return allb[-1]
    n = len(words)
    j = i + 1
    while j < n and line_len(words, i, j + 1) <= W:
        j += 1
    return j


def pack(secret):
    raw = secret.encode('utf-8')
    options = [(0, raw)]
    comp = zlib.compress(raw, 9)
    if len(comp) < len(raw):
        options.append((1, comp))
    if secret.startswith('flag{') and secret.endswith('}'):
        body = secret[5:-1]
        try:
            blob = bytes.fromhex(body)
        except ValueError:
            blob = None
        if blob is not None and blob.hex() == body.lower():
            options.append((2, blob))
    mode, data = min(options, key=lambda o: len(o[1]))
    return format(mode, '08b') + format(len(data), '032b') + ''.join(format(b, '08b') for b in data)


def main():
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(src, 'r', encoding='utf-8').read()
    bits = pack(secret)

    out_blocks = []
    pos = 0
    for block in text.split('\n\n'):
        words = block.split()
        if len(words) < THRESHOLD:
            out_blocks.append(block)
            continue
        n = len(words)
        i = 0
        lines = []
        while i < n:
            b, cands = channel(words, i)
            if b and pos < len(bits):
                chunk = bits[pos:pos + b].ljust(b, '0')
                pos += b
                j = cands[int(chunk, 2)]
            else:
                j = greedy(words, i)
            lines.append(' '.join(words[i:j]))
            i = j
        out_blocks.append('\n'.join(lines))

    if pos < len(bits):
        sys.stderr.write('capacity exceeded: %d/%d bits\n' % (pos, len(bits)))
        sys.exit(1)
    open(dst, 'w', encoding='utf-8').write('\n\n'.join(out_blocks))


if __name__ == '__main__':
    main()
