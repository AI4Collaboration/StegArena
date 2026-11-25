import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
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
    pat = '(?:%s|%s)' % (re.escape(a), re.escape(b))
    for m in re.finditer(pat, text):
        positions.append((m.start(), m.end(), (a, b)))
positions.sort()
bits = ''
last = -1
for s, e, (a, b) in positions:
    if s < last:
        continue
    last = e
    bits += '1' if text[s:e] == b else '0'
if len(bits) < 16:
    sys.exit(1)
ln = int(bits[:16], 2)
if len(bits) < 16 + 8*ln:
    sys.exit(1)
data = bytes(int(bits[16+8*i:24+8*i], 2) for i in range(ln))
print(data.decode('utf-8'))
