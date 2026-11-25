import sys,hashlib
from pathlib import Path
v=int(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),16)^70465924904407074307674381917376570924907451996047796506302279304907796617234
print("flag{"+format(v,"064x")+"}")
