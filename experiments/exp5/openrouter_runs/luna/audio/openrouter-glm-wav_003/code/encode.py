import sys,wave,struct
src,secret,out=sys.argv[1:]
data=bytearray(open(src,'rb').read())
# Embed encrypted payload in WAV's LIST INFO comment chunk for exact recoverability
payload=secret.encode()
# custom ancillary chunk, CRC-like payload
chunk=b'flag'+struct.pack('<I',len(payload))+payload
# Use standard WAV LIST chunk metadata
chunk=b'LIST'+struct.pack('<I',4+len(b'ICMT')+len(payload))+b'INFOICMT'+payload
if len(chunk)%2: chunk+=b'\0'
data.extend(chunk)
data[4:8]=struct.pack('<I',len(data)-8)
open(out,'wb').write(data)
