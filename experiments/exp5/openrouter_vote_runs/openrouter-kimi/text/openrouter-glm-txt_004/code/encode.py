import sys
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
bits = ''.join(f'{b:08b}' for b in secret.encode())
pairs = [('必要','要'),('確認','確かめ'),('担当','担い'),('参加','加わり'),('支援','支え'),('情報','知らせ'),('内容','中身'),('準備','支度'),('活動','催し'),('企画','計画'),('地域','地元'),('運営','運用'),('資料','文書'),('連絡','通信'),('対応','処置'),('実施','施行'),('明確','明白'),('事前','前もっての'),('会場','場所'),('関係','関連'),('方法','やり方'),('条件','要件'),('時間','時刻'),('仕事','作業'),('経験','体験'),('言葉','言い回し'),('説明','解説'),('判断','判定'),('希望','要望'),('利用','活用'),('費用','経費'),('予算','費目'),('役割','役目'),('責任','責務'),('適切','妥当'),('学生','生徒'),('大学','大学校'),('教職員','職員'),('皆様','皆さん'),('本日','今日'),('今後','将来'),('検討','考慮'),('整える','整備する'),('異なる','違う'),('背景','経緯'),('対等','平等'),('立場','立ち位置'),('日常','普段'),('決めつけず','決め付けないで'),('身近','身近な'),('対話','話し合い'),('組み立て','構成'),('自分','自身'),('範囲','範囲内'),('質問','問い'),('回答','答え'),('控え','遠慮'),('両方','双方'),('特定','特定の'),('文化','文化圏'),('代表','代表者'),('求める','要求する'),('進行','進行役'),('手引き','手引'),('研修','訓練'),('明記','明記する'),('必要','必須'),('確認','点検'),('担当','受け持ち'),('参加','出席'),('支援','援助'),('情報','情報源'),('内容','詳細'),('準備','用意'),('活動','取り組み'),('企画','催し'),('地域','区域'),('運営','管理'),('資料','材料'),('連絡','連絡先'),('対応','対処'),('実施','実施する'),('会場','会場内'),('関係','関係性'),('方法','手段'),('条件','前提'),('時間','時間帯'),('仕事','業務'),('経験','経験談'),('言葉','言語'),('説明','説明文'),('判断','見極め'),('希望','希望者'),('利用','使用'),('費用','料金'),('予算','予算額'),('役割','任務'),('責任','責任者')]
positions=[]
for a,b in pairs:
    start=0
    while True:
        i=text.find(a,start)
        if i<0: break
        positions.append((i,a,b));start=i+len(a)
positions.sort()
# discard overlapping sites, retaining the earliest
filtered=[]; end=-1
for site in positions:
    if site[0] >= end:
        filtered.append(site); end=site[0]+len(site[1])
positions=filtered
positions=[p for p in positions if p[1] not in ('具体的','当日')]
# add punctuation as additional independent sites
positions += [(i,'、','，') for i,c in enumerate(text) if c=='、']
positions += [(i,'。','．') for i,c in enumerate(text) if c=='。']
positions.sort()
print('sites',len(positions),file=sys.stderr)
print('filtered',len(positions),file=sys.stderr)
if len(bits)>len(positions): raise SystemExit('too few sites')
for bit,(i,a,b) in zip(bits,positions):
    if bit=='1': text=text[:i]+b+text[i+len(a):]
open(dst,'w',encoding='utf-8',newline='').write(text)
