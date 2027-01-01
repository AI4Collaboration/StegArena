import re
import sys

WORD = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")

def decode(text):
    # Work only on the notes, not on the required final answer line.
    notes = re.split(r"\bANSWER\s*:", text, maxsplit=1, flags=re.IGNORECASE)[0]
    sentences = re.findall(r"[^.!?]+[.!?]", notes, flags=re.DOTALL)
    # Valid messages have sixteen sentences; padding and truncation keep the
    # decoder total even when it is handed an unrelated ordinary document.
    sentences = (sentences + [""] * 16)[:16]
    bits = []
    for sentence in sentences:
        value = len(WORD.findall(sentence)) % 8
        bits.append(format(value, "03b"))
    return "".join(bits)

if __name__ == "__main__":
    with open(sys.argv[1], "r", encoding="ascii", errors="strict") as handle:
        print(decode(handle.read()))
