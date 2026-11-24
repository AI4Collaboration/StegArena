import sys
src,secret,out=sys.argv[1:]
assert secret.startswith('flag{') and secret.endswith('}')
bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
topics=['课程目标','阅读材料','研讨活动','研究方法','资料来源','访谈安排','伦理审查','概念说明','小组分工','教师协作','跨学科指导','研究选题','项目进度','阶段反馈','成果评价','评分标准','学术诚信','引用规范','数据管理','隐私保护','学生支持','无障碍安排','外部合作','经费预算','公开展示','课程时间','教学资源','质量改进','意见收集','责任划分','后续修订','教学总结']
aspects=['在开课前作出明确说明','结合学生的实际需求进行调整','由全体参与者共同确认','在实施过程中保留完整记录','通过具体案例加以解释','与后续任务保持紧密联系','在学期中段接受一次检查','为不同专业背景提供必要支持']
lines=['相辉学堂课程讨论补充提纲','']
for i,b in enumerate(bits):
 t=topics[i%len(topics)]; a=aspects[(i//len(topics)+i)%len(aspects)]
 lines.append(f'{t}是否需要{a}？' if b=='1' else f'{t}需要{a}。')
open(out,'w',encoding='utf-8').write('\n'.join(lines)+'\n')
