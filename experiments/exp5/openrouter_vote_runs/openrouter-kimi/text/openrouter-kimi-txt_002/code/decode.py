import sys,zlib,struct
text=open(sys.argv[1],encoding='utf-8').read()
bits=''
for para in text.strip().split('\n\n')[1:]:
    lines=para.splitlines()
    for line in lines[:-1]: bits+=str(len(line.split())%2)
raw=int(bits[:len(bits)//8*8],2).to_bytes(len(bits)//8,'big')
pos=raw.find(b'\x53\x47')
if pos<0:raise SystemExit('no embedded message')
n=struct.unpack('>H',raw[pos+2:pos+4])[0]
print(zlib.decompress(raw[pos+4:pos+4+n]).decode())
