import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steg import encode
encode(sys.argv[1], sys.argv[2].encode(), sys.argv[3])
