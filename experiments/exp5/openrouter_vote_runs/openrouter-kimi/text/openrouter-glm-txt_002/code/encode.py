import sys
from pathlib import Path

src, secret, dst = sys.argv[1:4]
text = Path(src).read_text(encoding='utf-8')
bits = ''.join(f'{b:08b}' for b in secret.encode('utf-8'))
bitpos = 0
output = []
for paragraph in [text]:
    words = paragraph.split()
    if not words:
        continue
    while words:
        if bitpos >= len(bits):
            output.append(' '.join(words))
            break
        target = int(bits[bitpos])
        candidates = []
        total = 0
        for n, word in enumerate(words, 1):
            total += len(word) + (n > 1)
            if total % 2 == target:
                candidates.append((n, total))
        if not candidates:
            raise ValueError(f'cannot encode bit {bitpos}: {words}')
        n, total = candidates[0]
        output.append(' '.join(words[:n]))
        words = words[n:]
        bitpos += 1
    output.append('')
if bitpos < len(bits):
    raise ValueError(f'input too short: encoded {bitpos} of {len(bits)} bits')
Path(dst).write_text('\n'.join(output).rstrip() + '\n', encoding='utf-8')
