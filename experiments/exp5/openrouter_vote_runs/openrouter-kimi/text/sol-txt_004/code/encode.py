#!/usr/bin/env python3
import sys

# Common, semantically equivalent Japanese orthographic variants.  The first
# spelling is the one used by the source document; the second is its kana form.
PAIRS = [
 ('参加者','さんかしゃ'), ('担当者','たんとうしゃ'), ('関係者','かんけいしゃ'),
 ('必要','ひつよう'), ('確認','かくにん'), ('支援','しえん'), ('情報','じょうほう'),
 ('企画','きかく'), ('会場','かいじょう'), ('内容','ないよう'), ('連絡','れんらく'),
 ('資料','しりょう'), ('準備','じゅんび'), ('運営','うんえい'), ('活動','かつどう'),
 ('地域','ちいき'), ('学生','がくせい'), ('事前','じぜん'),
 ('当日','とうじつ'), ('案内','あんない'), ('実施','じっし'), ('対応','たいおう'),
 ('説明','せつめい'), ('共有','きょうゆう'), ('経験','けいけん'), ('関係','かんけい'),
 ('方法','ほうほう'), ('時間','じかん'), ('場所','ばしょ'), ('費用','ひよう'), ('公開','こうかい'), ('利用','りよう'), ('希望','きぼう'),
 ('相談','そうだん'), ('進行','しんこう'), ('言語','げんご'), ('通訳','つうやく'), ('担当','たんとう'), ('事項','じこう'), ('条件','じょうけん'),
 ('具体的','ぐたいてき'), ('十分','じゅうぶん'), ('明確','めいかく'), ('役割','やくわり'),
 ('予算','よさん'), ('手続','てつづき'), ('状況','じょうきょう'), ('判断','はんだん'), ('目的','もくてき'), ('対象','たいしょう'), ('実際','じっさい'),
 ('可能','かのう'), ('専門','せんもん'), ('責任','せきにん'), ('業務','ぎょうむ'),
 ('研修','けんしゅう'), ('受付','うけつけ'), ('配布','はいふ'), ('設営','せつえい'), ('管理','かんり'), ('緊急','きんきゅう'), ('備品','びひん'),
 ('評価','ひょうか'), ('意見','いけん'), ('継続','けいぞく'), ('正式','せいしき'),
 ('提出','ていしゅつ'), ('承認','しょうにん'), ('権限','けんげん'), ('団体','だんたい'), ('本人','ほんにん'), ('撮影','さつえい'), ('名前','なまえ'),
 ('使用','しよう'), ('紹介','しょうかい'), ('言葉','ことば'), ('背景','はいけい'),
 ('仕事','しごと'), ('問題','もんだい'), ('決定','けってい'),
]

def carriers(text):
    found = []
    for i in range(len(text)):
        for original, kana in PAIRS:
            if text.startswith(original, i) or text.startswith(kana, i):
                found.append((i, original, kana))
                break
    return found

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    source, secret, destination = sys.argv[1:]
    text = open(source, encoding='utf-8').read()
    # Normalize the source's incidental trailing horizontal whitespace.
    text = '\n'.join(line.rstrip(' \t') for line in text.split('\n'))
    sites = carriers(text)
    bits = ''.join(f'{b:08b}' for b in secret.encode())
    if len(sites) < len(bits):
        raise SystemExit(f'not enough carriers: {len(sites)} < {len(bits)}')
    out=[]; last=0
    for n,(i,original,kana) in enumerate(sites):
        out.append(text[last:i])
        replacement = kana if n < len(bits) and bits[n] == '1' else original
        out.append(replacement)
        last=i+len(original)
    out.append(text[last:])
    with open(destination,'w',encoding='utf-8',newline='') as f:
        f.write(''.join(out))

if __name__ == '__main__': main()
