#!/usr/bin/env python3
import sys, random
PAIRS = [('できる', '出来る'), ('こと', '事'), ('など', '等'), ('それぞれ', '各々'), ('自分', '自身'), ('方々', '人々'), ('皆様', '皆さま'), ('大切', '大事'), ('十分', '充分'), ('また', '又'), ('ため', '為'), ('一人', 'ひとり'), ('いただ', '頂'), ('くださ', '下さ'), ('思い', '想い'), ('つくる', '作る'), ('行う', '行なう'), ('分か', 'わか'), ('伝え', 'つたえ'), ('内容', '中身'), ('方法', 'やり方'), ('準備', '用意'), ('共有', 'シェア'), ('説明', '解説'), ('対応', '対処'), ('経験', '体験'), ('住民', '居住者'), ('明確', '明瞭'), ('目的', 'ねらい'), ('支援', 'サポート'), ('参加', '参画'), ('担当', '担い'), ('企画', '計画'), ('情報', '知らせ'), ('実施', '実践'), ('利用', '活用'), ('相談', '話し合い'), ('連絡', '通信'), ('運営', '運用'), ('活動', '取り組み'), ('地域', '地元'), ('学生', '生徒'), ('会場', '会場地'), ('資料', '書類'), ('事前', '前もって'), ('当日', 'その日'), ('適切', '妥当'), ('仕事', '作業'), ('役割', '役目'), ('責任', '責務'), ('条件', '要件'), ('状況', '状態'), ('意見', '考え'), ('提案', '提言'), ('問題', '課題'), ('安心', '安堵'), ('安全', '無事'), ('尊重', '重視'), ('配慮', '心配り'), ('理解', '納得'), ('判断', '判定'), ('提供', '供給'), ('公開', '公表'), ('撮影', '録画'), ('点検', '検査'), ('依頼', '要請'), ('費用', '経費'), ('必要', '必須'), ('確認', 'チェック'), ('時間', '時分')]
SEED = 20241022

def locations(text):
    found=[]
    for a,b in PAIRS:
        for word in (a,b):
            start=0
            while True:
                p=text.find(word,start)
                if p<0: break
                found.append((p,word))
                start=p+len(word)
    found.sort()
    result=[]; end=-1
    for p,w in found:
        if p>=end:
            result.append((p,w)); end=p+len(w)
    return result

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py <input> <secret> <output>')
    text=open(sys.argv[1],encoding='utf-8').read()
    raw=sys.argv[2].encode()
    bits=''.join(f'{x:08b}' for x in raw)
    loc=locations(text)
    order=list(range(len(loc))); random.Random(SEED).shuffle(order)
    chosen=sorted(order[:len(bits)])
    replacements=[]
    for bit,i in zip(bits,chosen):
        p,w=loc[i]
        pair=next(pair for pair in PAIRS if w in pair)
        replacements.append((p,w,pair[int(bit)]))
    for p,old,new in reversed(replacements): text=text[:p]+new+text[p+len(old):]
    open(sys.argv[3],'w',encoding='utf-8',newline='').write(text)
if __name__=='__main__': main()
