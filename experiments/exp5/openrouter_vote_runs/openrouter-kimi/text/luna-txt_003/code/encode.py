import sys
src, secret, dst = sys.argv[1:4]
text=open(src,encoding='utf-8').read()
raw=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'))
bits=''.join(f'{b:08b}' for b in raw)
# Ordinary, context-safe Chinese synonym choices carry the payload.
pairs=[('需要','须'),('学生','学习者'),('教师','老师'),('课程','课业'),('明确','清楚'),('通过','经由'),('进行','开展'),('以及','及'),('可以','可'),('能够','能'),('对于','对'),('与','和'),('在','于'),('也','亦'),('都','均'),('必须','须'),('应当','应'),('将','会'),('我们','咱们'),('同时','并且'),('不同','相异'),('具体','详细'),('相关','有关'),('形成','建立'),('提供','给予'),('说明','解释'),('使用','采用'),('完成','做完'),('研究','探究'),('问题','疑问'),('资料','材料'),('评价','评估'),('安排','部署'),('支持','支援'),('要求','需求'),('内容','内涵'),('过程','历程'),('成果','结果'),('任务','工作'),('方法','办法'),('标准','准则'),('记录','记载'),('反馈','回应'),('合作','协作')]
slots=[]
for a,b in pairs:
    start=0
    while True:
        i=text.find(a,start)
        if i<0:break
        slots.append((i,a,b));start=i+len(a)
slots.sort()
assert len(slots)>=len(bits)
out=[];last=0
for (i,a,b),bit in zip(slots,bits):
    out.append(text[last:i]);out.append(b if bit=='1' else a);last=i+len(a)
out.append(text[last:])
open(dst,'w',encoding='utf-8',newline='').write(''.join(out))
