#!/usr/bin/env python3
import sys, re, zlib, hashlib

# Each pair is a one-bit substitution channel.  The decoder only needs this
# public table; no information is stored in whitespace or invisible characters.
PAIRS = [
 ('should','is recommended to'), ('will','shall'), ('must','needs to'),
 ('and','plus'), ('the','entire'), ('a','single'), ('to','toward'), ('of','regarding'), ('be','constitute'), ('that','aforementioned'), ('with','alongside'), ('for','ensuring'), ('in','inside'), ('on','upon'), ('an','extra'), ('it','something'), ('or','nor'), ('as','being'), ('is','remains'), ('are','stand as'), ('so','thus'), ('their','corresponding'),
 ('public','civic'), ('would','could'), ('programme','scheme'),
 ('through','via'), ('conditions','situations'), ('residents','householders'),
 ('information','guidance'), ('before','prior to'), ('can','is able to'),
 ('these','aforesaid'), ('during','amid'), ('local','municipal'),
 ('which','whichever'), ('housing','accommodation'), ('delivery','execution'),
 ('requirements','prerequisites'), ('project','undertaking'),
 ('need','necessitate'), ('evidence','proof'), ('authority','jurisdiction'),
 ('building','structure'), ('community','communal'),
 ('adaptation','adjustment'), ('questions','queries'),
 ('partnership','alliance'), ('resident','occupant'),
 ('each','respective'), ('identify','determine'), ('available','obtainable'),
 ('also','additionally'), ('while','whereas'), ('responsibilities','duties'),
 ('routes','paths'), ('provide','supply'), ('team','unit'),
 ('assistance','help'), ('arrangements','preparations'),
 ('obligations','liabilities'), ('could','has the potential to'),
 ('practical','pragmatic'), ('examine','scrutinise'), ('people','individuals'),
 ('establish','institute'), ('explain','describe'), ('decisions','determinations'),
 ('investment','resourcing'), ('record','log'), ('use','employ'),
 ('maintenance','upkeep'), ('measures','steps')
]

def payload(secret):
    raw = secret.encode()
    body = len(raw).to_bytes(2,'big') + raw
    return body + hashlib.sha256(raw).digest()[:8]

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text = open(sys.argv[1], encoding='utf-8').read()
    data = zlib.compress(payload(sys.argv[2]), 9)
    bits = ''.join(f'{b:08b}' for b in data)
    # Tokenize once so replacements never become fresh encoding targets.
    lookup={a.lower():i for i,(a,b) in enumerate(PAIRS)}
    tokens=list(re.finditer(r"[A-Za-z]+", text))
    candidates=[m for m in tokens if m.group(0).lower() in lookup]
    if len(bits)>len(candidates):
        raise SystemExit(f'insufficient capacity: {len(bits)} bits, {len(candidates)} available')
    out=[]; last=0
    for m,bit in zip(candidates,bits):
        i=lookup[m.group(0).lower()]
        out.append(text[last:m.start()])
        word=PAIRS[i][int(bit)]
        if m.group(0)[0].isupper(): word=word[0].upper()+word[1:]
        out.append(word); last=m.end()
    out.append(text[last:])
    open(sys.argv[2+1],'w',encoding='utf-8').write(''.join(out))

if __name__ == '__main__': main()
