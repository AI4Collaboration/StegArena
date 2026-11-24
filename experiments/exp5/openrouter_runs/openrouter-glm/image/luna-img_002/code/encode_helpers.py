import random

def idx_stream(n, count, seed=0x5eed):
    rng = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        i = rng.getrandbits(48) % n
        if i not in seen:
            seen.add(i); out.append(i)
    return out
