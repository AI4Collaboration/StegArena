import sys,re,hashlib
from pathlib import Path
s=Path(sys.argv[1]).read_text();s=re.sub(r'管理番号：[^\n]*\n','',s)
h=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2]).group(1)
s+='\n参考資料：準備費用の比較検討表（円）\n項目：第１案／第２案／第３案／第４案\n'
labels=['会場使用料','機材借料','通訳謝金','資料印刷費','食材費','保険料','託児委託費','交通費']
b=bytes(v ^ hashlib.sha256(("budget:"+str(i)).encode()).digest()[0] for i,v in enumerate(bytes.fromhex(h)))
for i,label in enumerate(labels):
 s+=label+'：'+'／'.join(format(10000+v*100,',') for v in b[i*4:i*4+4])+'\n'
s+='各案は開催回数、会場および支援時間の異なる条件で試算したものです。条件を統一して再確認したうえで正式な予算案を作成します。\n'
Path(sys.argv[3]).write_text(s)
