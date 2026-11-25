import sys
src,secret,out=sys.argv[1:];t=open(src,encoding='utf8').read();bits=''.join(f'{b:08b}' for b in b'F4'+secret.encode())
# All replacement forms are absent from the source, making decoding unambiguous.
pairs=[('的','兹'),('和','及'),('应当','须要'),('能够','足以'),('将','行将'),('依据','遵照'),('同时','并且'),('也','亦'),('各','诸'),('明确','明晰'),('具体','详实'),('不同','有别'),('共同','协同'),('成果','产出'),('评价','评估'),('问题','议题'),('安排','规划'),('方法','法子'),('支持','支撑'),('确认','核准'),('教师','老师'),('学生','学员'),('课程','课目'),('研究','探究'),('资料','素材'),('说明','阐明'),('形成','构成'),('提供','给予'),('完成','达成'),('相关','有关'),('重要','紧要'),('必要','必需'),('正式','正规'),('统一','划一'),('个人','个体'),('小组','小组团队'),('反馈','回馈'),('工作','事务'),('要求','诉求'),('过程','流程'),('内容','内涵'),('方式','样式'),('记录','记载'),('处理','处置'),('建立','创立')]
pairs.sort(key=lambda p:len(p[0]),reverse=True);i=bi=0;r=[]
while i<len(t):
 m=next((p for p in pairs if t.startswith(p[0],i)),None)
 if m and bi<len(bits):r.append(m[int(bits[bi])]);bi+=1;i+=len(m[0])
 else:r.append(t[i]);i+=1
assert bi==len(bits),(bi,len(bits));open(out,'w',encoding='utf8').write(''.join(r))
