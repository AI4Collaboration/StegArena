import re
import sys

pairs = [
    ("for now", "at present"),
    ("we will", "we'll"),
    ("also", "in addition"),
    ("from the team", "on our side"),
    ("this week", "during the week"),
    ("we are", "we're"),
    ("as planned", "on schedule"),
    ("cannot", "can't"),
    ("subsequently", "later on"),
    ("we have", "we've"),
    ("for example", "as an example"),
    ("will not", "won't"),
    ("in practice", "in operation"),
    ("do not", "don't"),
    ("at this stage", "at this point"),
    ("it is", "it's"),
    ("still", "nevertheless"),
    ("that is", "that's"),
    ("each day", "daily"),
    ("we can", "we're equipped to"),
    ("before", "ahead of"),
    ("we need", "we must"),
    ("after", "once"),
    ("the next step", "our next step"),
]

def positions(text, phrase):
    pat = r"(?<![a-z'])" + re.escape(phrase) + r"(?![a-z'])"
    return [m.start() for m in re.finditer(pat, text)]

def main():
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"\s+", " ", text)
    out = []
    for zero, one in pairs:
        p0 = positions(text, zero)
        p1 = positions(text, one)
        if p0 and (not p1 or p0[0] < p1[0]):
            out.append("0")
        elif p1:
            out.append("1")
        else:
            out.append("0")
    print("".join(out))

if __name__ == "__main__":
    main()
