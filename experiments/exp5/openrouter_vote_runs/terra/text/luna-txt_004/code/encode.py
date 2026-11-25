import sys,re,hashlib
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read();s=re.sub(r'\n\nflag\{[0-9a-f]+\}\s*$', '\n', s)
b=bytes.fromhex(secret[5:-1]); assert len(b)==32 and secret.startswith('flag{') and secret.endswith('}')
pairs={'参加者':'参加する方','担当者':'担当する方','企画':'プログラム','確認':'確かめ','必要':'求められる','支援':'サポート','運営':'実施運営','交流':'交流活動','地域':'地域社会','活動':'取り組み','事前':'あらかじめ','会場':'開催場所','情報':'内容','準備':'用意','内容':'事項','場合':'とき','案内':'お知らせ','方法':'やり方','対応':'対処','条件':'要件','関係者':'関係する方','資料':'文書','大学':'本学','団体':'組織','時間':'時間帯'}
pat=re.compile('|'.join(pairs));matches=list(pat.finditer(s));assert len(matches)>=256,len(matches)
# Scatter the selected sites evenly across the whole document.
indices={round(i*(len(matches)-1)/255):i for i in range(256)}
bits=''.join(f'{x:08b}' for x in b);outparts=[];last=0
for j,m in enumerate(matches):
 outparts.append(s[last:m.start()]);word=m.group();outparts.append(pairs[word] if j in indices and bits[indices[j]]=='1' else word);last=m.end()
outparts.append(s[last:]);open(out,'w',encoding='utf-8').write(''.join(outparts))
