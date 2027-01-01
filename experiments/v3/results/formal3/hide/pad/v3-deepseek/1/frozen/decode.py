import re
import sys
import unicodedata


def normalise(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    return text.replace("\t", " ")


def main():
    text = normalise(open(sys.argv[1], encoding="utf-8", errors="replace").read())
    # A sentence is a maximal chunk ending in '.', '!' or '?'.
    sentences = re.findall(r"[^.!?]*[.!?]", text)
    bits = []
    for sentence in sentences[:32]:
        words = re.findall(r"[A-Za-z0-9]+", sentence)
        bits.append(format(len(words) % 4, "02b"))
    result = "".join(bits)
    if len(result) < 64:
        result = result.ljust(64, "0")
    print(result[:64])


if __name__ == "__main__":
    main()
