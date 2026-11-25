#!/usr/bin/env python3
import sys

PAIRS = [
    ('学生','学子'),('教师','老师'),('课程','课业'),('应当','应该'),
    ('可以','可行'),('进行','推进'),('明确','明晰'),('了解','知悉'),
    ('使用','运用'),('讨论','商议'),('任务','差事'),('资料','材料'),
    ('目标','目的'),('成果','结果'),('要求','需求'),('部分','环节'),
    ('时间','日期'),('方式','方法'),('关系','关联'),('重要','重大'),
    ('合理','恰当'),('统一','一致'),('分别','各自'),('已经','早已'),
    ('以及','连同'),('将','会'),
    ('通过','经由'),
    ('相关','有关'),('具体','确切'),('形成','构成'),('提供','给予'),
    ('说明','阐明'),('研究','探究'),
    ('评价','评估'),
    ('记录','记载'),('支持','支撑'),('安排','部署'),('问题','疑问'),
    ('过程','历程'),('内容','内涵'),
    
    ('责任','职责'),('标准','准则'),
    ('计划','规划'),('项目','课题'),('管理','治理'),('信息','资讯'),
    ('公开','公示'),('实际','实在'),('共同','一同'),('不同','相异'),
    ('必要','必需'),('充分','充足'),('真实','真切'),
    ('准确','精确'),('及时','适时'),
    ('正式','正规'),('直接','径直'),
    ('同时','并且'),('也','亦'),
]

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input> <secret> <output>')
    text = open(sys.argv[1], encoding='utf-8').read()
    payload = sys.argv[2].encode('utf-8')
    data = len(payload).to_bytes(4, 'big') + payload
    bits = [(byte >> i) & 1 for byte in data for i in range(7, -1, -1)]
    capacity = sum(text.count(a) for a, _ in PAIRS)
    if len(bits) > capacity:
        raise SystemExit(f'insufficient capacity: {capacity} bits, need {len(bits)}')
    pos = 0
    for original, replacement in PAIRS:
        out = []
        start = 0
        while True:
            at = text.find(original, start)
            if at < 0:
                out.append(text[start:])
                break
            out.append(text[start:at])
            if pos < len(bits):
                out.append(replacement if bits[pos] else original)
                pos += 1
            else:
                out.append(original)
            start = at + len(original)
        text = ''.join(out)
    with open(sys.argv[3], 'w', encoding='utf-8', newline='') as f:
        f.write(text)

if __name__ == '__main__':
    main()
