import sys

def main():
 t=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if t[i+1:i+2]=='\u200b' else '0' for i,c in enumerate(t) if c==' ')
 print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))[:70].decode())
if __name__=='__main__':main()
