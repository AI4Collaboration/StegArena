import hashlib
def positions(total, count):
    seen=set(); out=[]
    i=0
    while len(out)<count:
        h=int.from_bytes(hashlib.sha256(b'pos%d'%i).digest()[:8],'big')
        p=h%total
        if p not in seen:
            seen.add(p); out.append(p)
        i+=1
    return out
