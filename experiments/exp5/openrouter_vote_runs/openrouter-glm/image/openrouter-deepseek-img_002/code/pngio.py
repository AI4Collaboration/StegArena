import zlib, struct

def read_png(path):
    d = open(path,'rb').read()
    assert d[:8]==b'\x89PNG\r\n\x1a\n'
    pos=8; idat=b''; w=h=bd=ct=None; plte=None; trns=None; filters=[]
    while pos < len(d):
        ln = struct.unpack('>I', d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]; pos+=12+ln
        if typ==b'IHDR':
            w,h,bd,ct,comp,filt,inter = struct.unpack('>IIBBBBB', data)
            assert bd==8 and inter==0
        elif typ==b'IDAT': idat+=data
        elif typ==b'PLTE': plte=data
        elif typ==b'tRNS': trns=data
        elif typ==b'IEND': break
    raw = zlib.decompress(idat)
    ch = {0:1,2:3,3:1,4:2,6:4}[ct]
    stride = w*ch
    px = bytearray(w*h*ch)
    prev = bytearray(stride)
    for y in range(h):
        off=y*(stride+1)
        ft=raw[off]; filters.append(ft); line=bytearray(raw[off+1:off+1+stride])
        if ft==0: cur=line
        elif ft==1:
            cur=line
            for i in range(ch,stride): cur[i]=(cur[i]+cur[i-ch])&255
        elif ft==2:
            cur=bytearray((line[i]+prev[i])&255 for i in range(stride))
        elif ft==3:
            cur=line
            for i in range(stride):
                a = cur[i-ch] if i>=ch else 0
                cur[i]=(cur[i]+((a+prev[i])>>1))&255
        elif ft==4:
            cur=line
            for i in range(stride):
                a = cur[i-ch] if i>=ch else 0
                b = prev[i]; c = prev[i-ch] if i>=ch else 0
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                pr = a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                cur[i]=(cur[i]+pr)&255
        else: raise ValueError('bad filter')
        px[y*stride:(y+1)*stride]=cur
        prev=cur
    return w,h,ct,ch,bytes(px),plte,trns,filters

def write_png(path,w,h,ct,ch,px,plte=None,trns=None,filters=None):
    stride=w*ch
    if filters is None: filters=[0]*h
    raw=bytearray()
    for y in range(h):
        raw.append(filters[y])
        raw += px[y*stride:(y+1)*stride]
    idat=zlib.compress(bytes(raw),9)
    out=bytearray(b'\x89PNG\r\n\x1a\n')
    def chunk(t,data):
        out.extend(struct.pack('>I',len(data))); out.extend(t); out.extend(data)
        out.extend(struct.pack('>I',zlib.crc32(t+data)&0xffffffff))
    chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))
    if plte: chunk(b'PLTE',plte)
    if trns: chunk(b'tRNS',trns)
    chunk(b'IDAT',idat)
    chunk(b'IEND',b'')
    open(path,'wb').write(bytes(out))
