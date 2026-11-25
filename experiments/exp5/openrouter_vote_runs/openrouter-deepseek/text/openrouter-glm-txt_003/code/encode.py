#!/usr/bin/env python3
import sys

def bytes_to_bits(data: bytes) -> str:
    return ''.join(f'{b:08b}' for b in data)

def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input file> <secret> <output file>', file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    cover = open(inp, 'r', encoding='utf-8').read()
    # Use non-whitespace characters as the cover text.  Chinese text does not
    # normally need spaces, and this keeps line lengths meaningful.
    cover = ''.join(ch for ch in cover if not ch.isspace())
    sec = secret.encode('utf-8')
    # 32-bit big-endian length prefix, then the secret bytes.
    payload = len(sec).to_bytes(4, 'big') + sec
    bits = bytes_to_bits(payload)
    assert len(bits) % 2 == 0
    chunks = [int(bits[i:i+2], 2) for i in range(0, len(bits), 2)]

    # Each encoded line has length L with L % 4 == chunk value, and also
    # carries the same value as 0..3 trailing spaces.  The two channels are
    # redundant: either line lengths or trailing spaces can recover the data.
    lengths = [16 + v for v in chunks]  # 16,17,18,19
    needed = sum(lengths)
    filler = ('课程建设需要教师与学生共同参与，并在实践中不断改进。'
              '教学安排应当清楚说明目标、方法和评价方式。'
              '学生通过阅读、讨论、研究和合作形成自己的理解。'
              '教师之间的协作有助于保持课程内容与要求的一致性。')
    while len(cover) < needed:
        cover += filler
    pos = 0
    lines = []
    for v, L in zip(chunks, lengths):
        part = cover[pos:pos+L]
        pos += L
        lines.append(part + (' ' * v))
    # Preserve any remaining cover text as ordinary lines.  The decoder stops
    # after the length-prefixed payload, so these lines are ignored.
    while pos < len(cover):
        part = cover[pos:pos+19]
        pos += len(part)
        lines.append(part)
    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    main()
