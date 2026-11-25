import sys, zlib

BITS_PER_LINE = 4  # trailing spaces 0..15 encode 4 bits per line

FIXES = [
    ('也。', '。'),
    ('选题经后', '选题经审定后'),
    ('按照研究须和学校现有制度', '按照研究规范和学校现有制度'),
    ('质量评价将并关注', '质量评价将一并关注'),
    ('评分标准将各说明', '评分标准将各自说明'),
    ('成员各解释', '成员各自解释'),
    ('及保留某项判断', '以及保留某项判断'),
    ('须无障碍支持的学生', '需要无障碍支持的学生'),
    ('须和学校', '须和学校'),
]


def clean(text: str) -> str:
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    for a, b in FIXES:
        text = text.replace(a, b)
    lines = [ln.rstrip() for ln in text.split('\n')]
    out = []
    blank = 0
    for ln in lines:
        if ln == '':
            blank += 1
            if blank <= 1:
                out.append('')
        else:
            blank = 0
            out.append(ln)
    return '\n'.join(out).strip('\n')


def wrap(text: str, width: int):
    lines = []
    for para in text.split('\n'):
        if para == '':
            lines.append('')
        else:
            for i in range(0, len(para), width):
                lines.append(para[i:i + width])
    return lines


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = clean(open(inp, encoding='utf-8').read())
    sec = secret.encode('utf-8')
    payload = len(sec).to_bytes(4, 'big') + sec + zlib.crc32(sec).to_bytes(4, 'big')
    bits = ''.join(f'{b:08b}' for b in payload)

    chosen = None
    for width in range(60, 0, -1):
        lines = wrap(text, width)
        capacity = sum(1 for ln in lines if ln) * BITS_PER_LINE
        if capacity >= len(bits):
            chosen = lines
            break
    if chosen is None:
        raise SystemExit('cover text too short')

    out = []
    pos = 0
    for ln in chosen:
        if ln and pos < len(bits):
            chunk = bits[pos:pos + BITS_PER_LINE].ljust(BITS_PER_LINE, '0')
            val = int(chunk, 2)
            pos += BITS_PER_LINE
            out.append(ln + ' ' * val)
        else:
            out.append(ln)

    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
