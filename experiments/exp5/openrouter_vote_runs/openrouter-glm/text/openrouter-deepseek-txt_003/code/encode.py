import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = format(len(data), '016b') + ''.join(format(b, '08b') for b in data)

PAIRS = [('应当','应该'), ('需要','必须'), ('通过','经过'), ('提供','给予'),
         ('要求','规定'), ('确保','保证'), ('形成','建立'), ('说明','解释'),
         ('进行','开展'), ('明确','清楚'), ('研究','调查'), ('课程','课业'),
         ('教师','老师'), ('学生','学员'), ('方法','办法'), ('资料','材料'),
         ('评价','评估'), ('讨论','研讨'), ('指导','辅导'), ('安排','部署'),
         ('问题','议题'), ('工作','任务'), ('时间','时段'), ('支持','支撑'),
         ('处理','处置'), ('关注','重视'), ('考察','考查'), ('判断','判定'),
         ('记录','记载'), ('完成','完结')]

positions = []
for a, b in PAIRS:
    for m in re.finditer(re.escape(a), text):
        positions.append((m.start(), m.end(), (a, b)))
positions.sort()
chosen = []
last = -1
for s, e, p in positions:
    if s >= last:
        chosen.append((s, e, p))
        last = e
print('capacity', len(chosen), 'needed', len(bits), file=sys.stderr)
assert len(chosen) >= len(bits)

res = list(text)
for i, bit in enumerate(bits):
    s, e, (a, b) = chosen[i]
    res[s:e] = b if bit == '1' else a
open(out, 'w', encoding='utf-8').write(''.join(res))
