import sys,math,hashlib
from pathlib import Path
ps=Path(sys.argv[1]).read_text().split('\n\n')
ref=(Path(__file__).resolve().parent.parent/'input/input.txt').read_text().split('\n\n')[9:-2]
n=0
for p in ps[9:-2]:
 i=ref.index(p);n+=i*math.factorial(len(ref)-1);ref.pop(i)
key=n.to_bytes(5,'big')
c=bytes.fromhex('e49def35b4d7f5ff2f43efa3fc0da2d0e4411ed8a478d241d3c36d165a59bc049118b857282b694aaa9b331a77dd43d4da2f0f79aa43c80d3edd210f1077684ef208dc95730e')
print(bytes(a^b for a,b in zip(c,hashlib.shake_256(key).digest(len(c)))).decode())
