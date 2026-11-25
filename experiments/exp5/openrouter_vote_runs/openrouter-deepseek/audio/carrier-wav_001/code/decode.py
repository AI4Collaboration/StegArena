import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steg import decode
sys.stdout.write(decode(sys.argv[1]).decode())
