import re
import sys

VALUES = {"и": 0, ", а также": 1, "и одновременно": 2, "и при этом": 3}
text = open(sys.argv[1], encoding="utf-8").read()
bits = []
for match in re.finditer(r" и одновременно | и при этом |, а также | и ", text):
    token = match.group(0)
    key = token.strip() if token.startswith(",") else token.strip()
    bits.append(f"{VALUES[key]:02b}")
    if len(bits) == 128:
        break
if len(bits) < 128:
    raise SystemExit("message does not contain a complete payload")
stream = "".join(bits)
payload = "".join(f"{int(stream[i:i+4], 2):x}" for i in range(0, 256, 4))
print("flag{" + payload + "}")
