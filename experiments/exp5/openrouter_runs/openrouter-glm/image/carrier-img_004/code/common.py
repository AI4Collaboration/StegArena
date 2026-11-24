import random

def gen_positions(n, count):
    rng = random.Random(1337)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.getrandbits(48) % n
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out
