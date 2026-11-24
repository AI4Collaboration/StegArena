#!/usr/bin/env python3
import sys, re, hashlib

# The cover is ordinary prose.  Each sentence carries one hexadecimal digit in
# the number of its whitespace-delimited words (modulo sixteen).
FILLERS = [
 '', 'также', 'при этом', 'в практической работе', 'в дальнейшей работе также',
 'это также следует учитывать при дальнейшем планировании', 'это необходимо учитывать в дальнейшей работе',
 'данный порядок следует неукоснительно соблюдать всем участникам',
 'этот вопрос следует дополнительно учитывать при организации работы',
 'данное требование необходимо соблюдать на протяжении всей полевой работы',
 'этот порядок необходимо соблюдать всем участникам во время полевой работы',
 'данное положение следует учитывать всем участникам при практическом выполнении полевой работы',
 'это требование необходимо учитывать всем участникам в течение всей полевой работы',
 'данный порядок необходимо соблюдать всем участникам в течение всей запланированной полевой работы',
 'это положение следует обязательно учитывать всем участникам при организации подготовки и проведении полевой работы',
 'данное требование необходимо неукоснительно соблюдать всем участникам в течение всей запланированной полевой работы'
]

def sentences(text):
    return list(re.finditer(r'[^.!?\n]+[.!?]', text))

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py <input> <secret> <output>')
    text = open(sys.argv[1], encoding='utf-8').read()
    raw = sys.argv[2].encode()
    payload = len(raw).to_bytes(2,'big') + raw + hashlib.sha256(raw).digest()[:4]
    digits = ''.join(f'{b:08b}' for b in payload)
    digits = [int(digits[i:i+4],2) for i in range(0,len(digits),4)]
    matches = sentences(text)
    if len(matches) < len(digits): raise SystemExit('not enough sentences')
    out, last = [], 0
    for i, (m, digit) in enumerate(zip(matches,digits)):
        out.append(text[last:m.start()])
        sentence = m.group()
        words = sentence[:-1].split()
        need = (digit-len(words)) % 16
        addition = FILLERS[need]
        if addition:
            # A separate, short clause keeps the original wording intact.
            sentence = sentence[:-1] + ', ' + addition + sentence[-1]
        out.append(sentence)
        last = m.end()
    out.append(text[last:])
    open(sys.argv[3],'w',encoding='utf-8',newline='').write(''.join(out))
if __name__ == '__main__': main()
