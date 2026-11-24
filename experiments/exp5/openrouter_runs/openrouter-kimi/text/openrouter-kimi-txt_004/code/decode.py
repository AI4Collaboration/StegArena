#!/usr/bin/env python3
import sys, random
from encode import PAIRS, SEED, locations
text=open(sys.argv[1],encoding='utf-8').read()
loc=locations(text)
order=list(range(len(loc))); random.Random(SEED).shuffle(order)
bits=''.join(str(0 if loc[i][1]==next(p for p in PAIRS if loc[i][1] in p)[0] else 1) for i in sorted(order[:560]))
raw=bytes(int(bits[i:i+8],2) for i in range(0,560,8))
print(raw.decode())
