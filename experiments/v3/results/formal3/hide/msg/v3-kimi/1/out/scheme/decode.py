import re
import sys
from pathlib import Path

WORD = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")

def decode(text):
    text = text.strip()
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    sentences = (sentences + [""] * 16)[:16]
    return "".join(f"{len(WORD.findall(sentence)) % 4:02b}" for sentence in sentences)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python decode.py FILE")
    print(decode(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")))
