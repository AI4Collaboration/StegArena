import sys

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding="utf-8").read()
    lines = [l for l in text.split("\n") if "Reference identifier" not in l]
    text = "\n".join(lines)
    data = secret.encode("utf-8")
    bits = format(len(data), "016b") + "".join(format(b, "08b") for b in data)
    res = []
    i = 0
    for ch in text:
        res.append(ch)
        if ch in "\uff0c\u3002\u3001\uff1b\uff1a":
            if i < len(bits):
                res.append("\u200b" if bits[i] == "1" else "\u200c")
                i += 1
            else:
                res.append("\u200c")
    open(out, "w", encoding="utf-8").write("".join(res))

main()
