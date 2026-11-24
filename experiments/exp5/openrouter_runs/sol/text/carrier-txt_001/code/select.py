import sys,re,math
sys.path.insert(0,'/workspace/code')
from lexicon import PAIRS
from pathlib import Path
wanted='will programme provide include including requirements clear proposed responsibilities organisation organisations organisational neighbourhoods neighbourhood prioritisation centres benefits funding funded maintenance monitoring monitor assessment assessments reviewed reviewers practical understandable relevant initial period periods implementation implement collects collecting documented specify specifications specified identify identified understanding understand understood partners commitment commitments uncertainties concerns allow allows allowing assist providing sufficiently consistent reliability through among while also particularly therefore independently carefully directly routine particularly concrete meaningful full transport buildings routes route homes planting meetings examine questions teams changes improved improvements research researchers academic perspective discussion useful considering recommend recommendations requires reduce reduced potential selecting selected use usable protect protections address coordinate proceed begin begins checks publishing expected retain evidence together under over timely rapidly unreasonable duration prolonged contractors suppliers anticipated temporary investigated reimburse remedial remedy inspection experience experiences experiencing ordinary retained required costs effectiveness operating operational management managing administrative oversee evaluated evaluating assess'.split()
pairs=[(a,b) for a,b in PAIRS if a in wanted]
text=Path('/workspace/input/input.txt').read_text()
n=sum(len(re.findall(r'\b'+a+r'\b',text,re.I)) for a,b in pairs)
for k in range(n//2):
 if math.comb(n,k).bit_length()>281:break
print('n,k,bits',n,k,math.comb(n,k).bit_length())
Path('/workspace/code/safe_pairs.py').write_text('PAIRS='+repr(pairs)+'\n')
