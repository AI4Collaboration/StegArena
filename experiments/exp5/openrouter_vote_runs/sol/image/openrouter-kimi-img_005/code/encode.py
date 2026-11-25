import sys,struct,zlib,random,hashlib

def locations(n,count):
    return random.Random(719043821).sample(range(n),count)

def load(path):
    blob=open(path,'rb').read(); chunks=[]; pos=8
    while pos<len(blob):
        size=int.from_bytes(blob[pos:pos+4],'big'); typ=blob[pos+4:pos+8]; data=blob[pos+8:pos+8+size]; chunks.append((typ,data));pos+=12+size
    w,h,depth,color,*_=struct.unpack('>IIBBBBB',chunks[0][1]);assert depth==8 and color==2
    raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; pixels=bytearray();prev=bytearray(stride);filters=[]
    for y in range(h):
        f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        for x in range(stride):
            a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
            if f==0:v=0
            elif f==1:v=a
            elif f==2:v=b
            elif f==3:v=(a+b)//2
            else:
                p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            row[x]=(row[x]+v)&255
        pixels.extend(row);prev=row
    return chunks,pixels,stride,filters

def save(path,chunks,pixels,stride,filters):
    out=bytearray();prev=bytearray(stride)
    for y,f in enumerate(filters):
        row=pixels[y*stride:(y+1)*stride];out.append(f)
        for x in range(stride):
            a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
            if f==0:v=0
            elif f==1:v=a
            elif f==2:v=b
            elif f==3:v=(a+b)//2
            else:
                p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            out.append((row[x]-v)&255)
        prev=row
    result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
    for t,d in chunks:
        if t==b'IDAT':
            if done:continue
            d=zlib.compress(out,6);done=True
            for start in range(0,len(d),65536):
                part=d[start:start+65536]
                result.extend(struct.pack('>I',len(part))+t+part+struct.pack('>I',zlib.crc32(t+part)))
            continue
        result.extend(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)))
    open(path,'wb').write(result)

if __name__=='__main__':
    from PIL import Image
    import tempfile,os
    with tempfile.NamedTemporaryFile(suffix='.png',delete=False) as tmp: name=tmp.name
    im=Image.open(sys.argv[1]).convert('RGB'); im=im.resize((1280,720),Image.Resampling.LANCZOS);
    import io
    buf=io.BytesIO();im.save(buf,format='JPEG',quality=92);buf.seek(0);im=Image.open(buf);im.save(name)
    chunks,pixels,stride,filters=load(name);os.unlink(name); s=sys.argv[2].encode(); payload=len(s).to_bytes(2,'big')+s; mask=hashlib.shake_256(b'landscape-v1').digest(len(payload));payload=bytes(a^b for a,b in zip(payload,mask))
    for i,p in enumerate(locations(len(pixels),len(payload)*8)):
        pixels[p]=(pixels[p]&254)|((payload[i//8]>>(7-i%8))&1)
    save(sys.argv[3],chunks,pixels,stride,filters)
