import sys,re,math
pairs=[('学生','同学'),('教师','老师'),('资料','材料'),('应当','应该'),('说明','解释'),('评价','评估'),('成果','结果'),('问题','议题'),('需要','须要'),('支持','协助'),('要求','规定'),('任务','工作'),('内容','事项'),('相关','有关'),('使用','运用'),('必须','务必'),('能够','可以'),('具体','详细'),('明确','清楚'),('不同','各类'),('安排','计划'),('提供','给予'),('依据','根据'),('确认','核实'),('完成','做好'),('了解','认识'),('重要','关键'),('指导','辅导'),('通过','经过'),('主要','重点'),('选择','选用'),('实际','真实'),('方式','办法'),('个人','个体')]
reference=open('/workspace/input/input.txt',encoding='utf8').read(); s=open(sys.argv[1],encoding='utf8').read(); assert len(s)==len(reference)
ms=list(re.finditer('|'.join(x for x,y in pairs),reference)); n=len(ms); k=65; v=0
for j,m in enumerate(ms):
 if not k: break
 if s[m.start():m.end()]!=m.group(): k-=1
 else: v+=math.comb(n-j-1,k-1)
assert not k and v<2**256
print('flag{'+f'{v:064x}'+'}')
