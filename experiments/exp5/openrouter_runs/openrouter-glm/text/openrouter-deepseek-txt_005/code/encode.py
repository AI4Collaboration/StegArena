import sys, base64, zlib
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, encoding='utf-8').read()
b = base64.b64encode(zlib.compress(secret.encode(),9)).decode().rstrip('=')
chars = ['\u200b','\u200c','\u200d','\u2060','\u2061','\u2062','\u2063','\u2064','\u206a','\u206b','\u206c','\u206d','\u206e','\u206f','\u2065','\u180e','\u00ad','\u2066','\u2067','\u2068','\u2069','\u200e','\u200f','\u202a','\u202b','\u202c','\u202d','\u202e','\u034f','\u180b','\u180c','\u180d','\u180f','\ufe00','\ufe01','\ufe02','\ufe03','\ufe04','\ufe05','\ufe06','\ufe07','\ufe08','\ufe09','\ufe0a','\ufe0b','\ufe0c','\ufe0d','\ufe0e','\ufe0f','\u0488','\u0489','\u048a','\u048b','\u048c','\u048d','\u048e','\u048f','\u0300','\u0301','\u0302','\u0303','\u0304','\u0305','\u0306']
m = {c:i for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/')}
payload = ''.join(chars[m[c]] for c in b) + '\u0307'
lines = data.split('\n')
k = len(payload)
per = k // 40 + 1
pos = 0
for i in range(len(lines)):
    if pos >= k: break
    if lines[i].strip() and len(lines[i].split(" "))>3:
        words = lines[i].split(' ')
        j = min(len(words)//2, len(words)-1)
        words[j] = words[j] + payload[pos:pos+per]
        pos += per
        lines[i] = ' '.join(words)
assert pos >= k, (pos,k)
open(out,'w',encoding='utf-8').write('\n'.join(lines))
