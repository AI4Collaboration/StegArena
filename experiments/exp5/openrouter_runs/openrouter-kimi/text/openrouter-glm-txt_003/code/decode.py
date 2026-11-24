import sys
text=open(sys.argv[1],encoding='utf-8').read()
pairs = [('相关',['相关','有关','关联','相应']),('提供',['提供','给出','给予','供应']),('处理',['处理','应对','处置','办理']),('安排',['安排','规划','部署','布置']),('评价',['评价','评估','评议','评判']),('研究',['研究','探究','钻研','研析']),('学生',['学生','学员','学子','同窗']),('教师',['教师','老师','教员','师资']),('课程',['课程','课业','教程','课目']),('成果',['成果','结果','成效','产出']),('问题',['问题','议题','疑问','课题']),('支持',['支持','支撑','支援','扶持']),('记录',['记录','记载','纪录','记下']),('判断',['判断','判定','论断','判别']),('教学',['教学','授课','教导','讲授']),('具体',['具体','详细','详尽','细化'])]
slots=[]
for a,words in pairs:
    for v,word in enumerate(words):
        start=0
        while True:
            i=text.find(word,start)
            if i<0: break
            slots.append((i,len(word),v)); start=i+len(word)
slots.sort(key=lambda x:(x[0],-x[1]))
filtered=[]
for pos,n,v in slots:
    if not filtered or pos>=filtered[-1][0]+filtered[-1][1]: filtered.append((pos,n,v))
bits=''.join(f'{v:02b}' for _,_,v in filtered)
out=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
print(out.decode())
