import sys
PAIRS = [('学生', '学员'), ('教师', '老师'), ('研究', '探究'), ('相关', '有关'), ('提供', '给予'), ('说明', '阐明'), ('安排', '部署'), ('评价', '评估'), ('问题', '议题'), ('过程', '流程'), ('教学', '授课'), ('学习', '研习'), ('记录', '记载'), ('支持', '支撑'), ('依据', '根据'), ('完成', '达成'), ('处理', '处置'), ('帮助', '协助'), ('确保', '保证'), ('共同', '一起'), ('必要', '必需'), ('充分', '充足'), ('及时', '适时'), ('正式', '正规'), ('需要', '须'), ('资料', '材料'), ('明确', '清楚'), ('进行', '开展'), ('形成', '建立'), ('成果', '结果'), ('方法', '方式'), ('工作', '任务'), ('确认', '核实'), ('反馈', '回应'), ('讨论', '研讨'), ('参与', '参加'), ('使用', '采用'), ('了解', '理解'), ('分别', '各自'), ('公开', '公布'), ('持续', '连续'), ('相应', '对应'), ('所有', '全部')]
src, secret, out = sys.argv[1:]
text = open(src, encoding='utf-8').read()
data = secret.encode()
bits = ''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big') + data)
pos = 0
for a,b in PAIRS:
    start = 0
    while pos < len(bits):
        i = text.find(a, start)
        if i < 0: break
        if bits[pos] == '1': text = text[:i] + b + text[i+len(a):]
        start = i + (len(b) if bits[pos] == '1' else len(a))
        pos += 1
    if pos >= len(bits): break
if pos < len(bits): raise ValueError(f'capacity exhausted at {pos}/{len(bits)}')
open(out,'w',encoding='utf-8').write(text)
