import sys
from pathlib import Path

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input secret output')
    text=Path(sys.argv[1]).read_text(encoding='utf-8')
    data=sys.argv[2].encode('utf-8')
    payload=len(data).to_bytes(2,'big')+data
    bits=''.join(f'{x:08b}' for x in payload)
    # Encode bits in the choice of ordinary or non-breaking spaces. No text is added.
    spaces=[i for i,c in enumerate(text) if c==' ']
    if len(spaces)<len(bits): raise SystemExit('not enough spaces')
    chars=list(text)
    for i,bit in zip(spaces,bits):
        if bit=='1': chars[i]='\u00a0'
    Path(sys.argv[3]).write_text(''.join(chars),encoding='utf-8')
if __name__=='__main__': main()
