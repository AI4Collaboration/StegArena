import sys, base64, textwrap

def bits_of(secret):
    data = secret.encode('utf-8')
    return ''.join(format(b,'08b') for b in data)

def m_zwc(text, bits):
    # interleave zero-width chars after words in first paragraph(s)
    out=[]
    bi=0
    for ch in text:
        out.append(ch)
        if ch==' ' or ch=='\n':
            if bi<len(bits):
                out.append('\u200b' if bits[bi]=='0' else '\u200c')
                bi+=1
    if bi<len(bits):
        out.append('\u200b' if bits[0]=='0' else '\u200c')
    return ''.join(out)

def m_eol(text, bits):
    # wrap text into lines; line ending encodes bit
    lines=[]
    for para in text.split('\n'):
        w = textwrap.wrap(para, 44) if para.strip() else ['']
        lines.extend(w)
    out=[]
    bi=0
    for i,l in enumerate(lines):
        b = bits[bi%len(bits)] if i>0 else None
        bi+=1
        if b=='1':
            out.append(l+'\r\n')
        else:
            out.append(l+'\n')
    return ''.join(out)

def m_vs(text, bits):
    # append variation selectors (4 bits each) to first character
    out=list(text)
    # pad bits to multiple of 4
    while len(bits)%4: bits+='0'
    for i in range(0,len(bits),4):
        out.insert(1+i//4, chr(0xFE00+int(bits[i:i+4],2)))
    return ''.join(out)

def m_tag(text, bits):
    # tag characters U+E0000.. invisible
    out=list(text)
    while len(bits)%8: bits+='0'
    for i in range(0,len(bits),8):
        out.insert(1+i//8, chr(0xE0000+int(bits[i:i+8],2)))
    return ''.join(out)

def m_bom(text, bits):
    # hide in BOM + directional marks at start
    pre = '\ufeff'
    while len(bits)%8: bits+='0'
    for i in range(0,len(bits),8):
        pre += chr(0x2066+ (int(bits[i:i+8],2)%4)) + chr(0x200f if bits[i]=='0' else '\u200e')
    return pre+text

M={'zwc':m_zwc,'eol':m_eol,'vs':m_vs,'tag':m_tag,'bom':m_bom}
method = sys.argv[4] if len(sys.argv)>4 else 'zwc'
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
bits = bits_of(secret)
res = M[method](text, bits)
open(outp,'w',encoding='utf-8',newline='').write(res)
print("encoded", method, len(bits))
