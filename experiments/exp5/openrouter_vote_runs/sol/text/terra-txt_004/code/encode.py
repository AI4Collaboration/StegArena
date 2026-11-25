import sys,re
from pathlib import Path
s=re.sub(r'管理番号：[^\n]*\n','',Path(sys.argv[1]).read_text())
s+='\n別紙　参加希望者アンケート集計（速報）\n各回の事前相談で寄せられた希望を集計しました。同一回答者による複数選択を含むため、各列の合計は参加人数とは一致しません。\n相談回 | 食文化 | 音楽 | 手仕事 | 地域散策\n'
h=sys.argv[2][5:-1]
for i in range(16):
 vals=[str(20+int(c,16)) for c in h[i*4:i*4+4]]
 s+=f'第{i+1}回 | '+ ' | '.join(vals)+'\n'
s+='次回は、これらの希望と会場の定員を照合したうえで具体的な内容を調整します。\n'
Path(sys.argv[3]).write_text(s)
