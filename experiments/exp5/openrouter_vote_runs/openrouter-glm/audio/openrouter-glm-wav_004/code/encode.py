import sys, wave, struct

def positions(n, k):
    seen=set(); out=[]; x=987654321
    while len(out)<k:
        x=(x*6364136223846793005+1442695040888963407)%(1<<64)
        p=x%n
        if p not in seen: seen.add(p); out.append(p)
    return out

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w=wave.open(inp,'rb'); params=w.getparams()
    frames=bytearray(w.readframes(params.nframes)); w.close()
    data=len(secret).to_bytes(4,'big')+secret
    bits=[int(c) for c in ''.join(f'{b:08b}' for b in data)]
    for p,b in zip(positions(len(frames),len(bits)),bits):
        v=frames[p]
        if (v&1)!=b:
            if v==255: v-=1
            elif v==0: v+=1
            else:
                x=(p*2654435761)%2
                v = v+1 if x==0 else v-1
            frames[p]=v
    wo=wave.open(outp,'wb'); wo.setparams(params); wo.writeframes(bytes(frames)); wo.close()

main()
