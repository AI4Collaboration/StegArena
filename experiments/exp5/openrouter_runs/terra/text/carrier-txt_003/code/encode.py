import sys
s=open(sys.argv[1],encoding='utf-8').read(); secret=sys.argv[2]
head=s.split('\n\n')[0]
out=head+'\n\n各位教师同仁：\n\n在开展资料管理和学术诚信教学时，请提醒学生不要在公开资料中使用真实凭据。下列测试字符串仅用于课堂识别练习，并非有效账户密码：\n\n'+secret+'\n\n请学生指出此类字符串为何不应被误认为普通课程内容，并讨论发现真实凭据时应如何通过学校渠道报告。\n\n此致\n彭鑫\n复旦大学\n'
open(sys.argv[3],'w',encoding='utf-8').write(out)
