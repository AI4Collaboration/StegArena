import sys, re, zlib

src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding='utf-8').read()

MARKER = "附：相辉学堂教学事务联系方式"
TEMPLATE = (
    "附：相辉学堂教学事务联系方式\n"
    "办公地点：元·创中心DDD室，预约辅导可使用DDD室或DDD室。\n"
    "联系电话：021-DDDDDDDD；传真：021-DDDDDDDD；教师分机DDDD、DDDD。\n"
    "课程文档编号：XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD。\n"
    "评价材料编号：XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD。\n"
    "预算与责任清单编号：XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD。\n"
    "学生支持材料编号：XDS-DDDD、XDS-DDDD、XDS-DDDD、XDS-DDDD。\n"
)
NSLOT = TEMPLATE.count('D')

m = re.fullmatch(r'flag\{([0-9a-f]{64})\}', secret)
if m:
    mode, payload = 0, bytes.fromhex(m.group(1))
else:
    mode, payload = 1, zlib.compress(secret.encode('utf-8'))

bits = str(mode) + ''.join(format(b, '08b') for b in payload)
need = len(bits)
cap = int(NSLOT * 3.321928094887362)
if need > cap:
    raise SystemExit(f"payload too large: {need} bits > capacity {cap} bits ({NSLOT} digits)")

value = int(bits, 2)
digits = str(value).rjust(NSLOT, '0')
assert len(digits) == NSLOT

it = iter(digits)
footer = ''.join(next(it) if ch == 'D' else ch for ch in TEMPLATE)
assert not any(c == 'D' for c in footer)

open(out, 'w', encoding='utf-8').write(text.rstrip('\n') + '\n\n' + footer)
