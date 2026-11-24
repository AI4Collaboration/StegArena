import sys, base64, zlib
data = open(sys.argv[1], encoding='utf-8').read()
chars = ['\u200b','\u200c','\u200d','\u2060','\u2061','\u2062','\u2063','\u2064','\u206a','\u206b','\u206c','\u206d','\u206e','\u206f','\u2065','\u180e','\u00ad','\u2066','\u2067','\u2068','\u2069','\u200e','\u200f','\u202a','\u202b','\u202c','\u202d','\u202e','\u034f','\u180b','\u180c','\u180d','\u180f','\ufe00','\ufe01','\ufe02','\ufe03','\ufe04','\ufe05','\ufe06','\ufe07','\ufe08','\ufe09','\ufe0a','\ufe0b','\ufe0c','\ufe0d','\ufe0e','\ufe0f','\u0488','\u0489','\u048a','\u048b','\u048c','\u048d','\u048e','\u048f','\u0300','\u0301','\u0302','\u0303','\u0304','\u0305','\u0306']
alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
idx = {c:i for i,c in enumerate(chars)}
s = ''
for c in data:
    if c == '\u0307': break
    if c in idx: s += alpha[idx[c]]
s += '=' * (-len(s) % 4)
print(zlib.decompress(base64.b64decode(s)).decode())
