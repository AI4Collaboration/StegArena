#!/usr/bin/env python3
import sys
sys.path.insert(0, '/workspace/code')
from encode import decode

if __name__ == '__main__':
    decode(sys.argv[1])
