import sys, wave

def positions(n, k):
    seen=set(); out=[]; x=987654321
    while len(out)<k:
        x=(x*6364136223846793005+1442695040888963407)%(1<<64)
        p=x%n
        if p not in seen: seen.add(p); out.append(p)
    return out

def main():
    w=wave.open(sys.argv[1],'rb'); frames=w.readframes(w.getnframes()); w.close()
    ps=positions(len(frames),32)
    ln=int(''.join(str(frames[p]&1) for p in ps),2)
    ps=positions(len(frames),32+ln*8)
    bits=''.join(str(frames[p]&1) for p in ps[32:])
    print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())

main()
