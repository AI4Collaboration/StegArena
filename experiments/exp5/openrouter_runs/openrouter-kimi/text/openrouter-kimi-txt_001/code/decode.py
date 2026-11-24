import sys
text=open(sys.argv[1],encoding='utf-8').read()
normal=",.;:-'’“”()!?/"; alt='،․؛∶‐ʼ″❨❩❗❔⁄'
positions=[i for i,c in enumerate(text) if c in normal+alt]
bits=''.join('1' if text[positions[(i*len(positions))//576]] in alt else '0' for i in range(576))
n=int(bits[:16],2)
print(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)).decode())
