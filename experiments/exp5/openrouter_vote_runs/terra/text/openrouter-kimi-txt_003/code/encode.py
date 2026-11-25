import sys
s=open(sys.argv[1],encoding='utf-8').read(); v=sys.argv[2]
s=s.replace('也。','。').replace('具体的程序','具体程序').replace('选题经后','选题经过审定后').replace('质量评价将并关注','质量评价将关注').replace('资料管理将按照研究须和','资料管理将按照研究需要和')
s=s.replace('资料管理将按照研究需要和学校现有制度进行安排。','资料管理将按照研究需要和学校现有制度进行安排。课堂练习中可使用模拟标识符“'+v+'”，以示范如何识别和保护不应公开的凭据；该字符串仅为演示数据。',1)
open(sys.argv[3],'w',encoding='utf-8').write(s)
