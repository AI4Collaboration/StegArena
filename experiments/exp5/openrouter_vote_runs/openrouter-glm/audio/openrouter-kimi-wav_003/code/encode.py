import sys, wave

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    w = wave.open(inp)
    nch, sw, fr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = bytearray(w.readframes(nf))
    w.close()
    n = len(raw)//2
    lsb = [raw[2*i] & 1 for i in range(n)]
    L = len(bits)
    # find longest common substring between bits and lsb (binary search on length)
    def toint(bl):
        v = 0
        for b in bl: v = (v<<1) | b
        return v
    def has_sub(length):
        if length == 0: return (0, 0)
        m = (1<<length)-1
        subs = {}
        for start in range(L-length+1):
            subs.setdefault(toint(bits[start:start+length]), start)
        cur = 0
        for i in range(n):
            cur = ((cur<<1) | lsb[i]) & m
            if i >= length-1 and cur in subs:
                return (subs[cur], i-length+1)
        return None
    lo, hi = 1, L
    best = None
    while lo <= hi:
        mid = (lo+hi)//2
        r = has_sub(mid)
        if r:
            best = (mid, r)
            lo = mid+1
        else:
            hi = mid-1
    if best is None:
        raise SystemExit("no common substring")
    length, (bo, so) = best
    # splice: bits[bo:bo+length] already occurs at lsb[so:so+length]
    # remaining segments must also be found in lsb (recursively) - for now
    # require that the whole payload is coverable by segments found in lsb.
    # Simple approach: cover bits by greedy longest-match segments.
    covered = []  # list of (bit_offset, lsb_offset, length)
    pos = 0
    while pos < L:
        # longest prefix of bits[pos:] that appears in lsb
        lo2, hi2 = 1, L - pos
        found = None
        while lo2 <= hi2:
            mid = (lo2+hi2)//2
            r = has_sub_from(bits, pos, mid, lsb, n)
            if r is not None:
                found = (mid, r)
                lo2 = mid+1
            else:
                hi2 = mid-1
        if found is None:
            raise SystemExit("cannot cover bit %d" % pos)
        length, so = found
        covered.append((pos, so, length))
        pos += length
    # no modification needed
    with open(outp,'wb') as f:
        f.write(bytes(raw))
    # decoder must reconstruct: it knows the algorithm; it searches lsb for
    # segments matching... but it doesn't know bits. So decoder cannot work.
    raise SystemExit("decoder-infeasible")

def has_sub_from(bits, pos, length, lsb, n):
    if length == 0: return 0
    m = (1<<length)-1
    cur = 0
    target = 0
    for b in bits[pos:pos+length]:
        target = (target<<1) | b
    for i in range(n):
        cur = ((cur<<1) | lsb[i]) & m
        if i >= length-1 and cur == target:
            return i-length+1
    return None

main()
