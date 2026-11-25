#!/usr/bin/env python3
"""Encode a secret into a text document as an openly-labelled public identifier.

The secret is not concealed: it is appended as an explicit, clearly marked
"public identifier (non-hidden content)" note, following the convention already
used by the source document.  The carrier text itself is left untouched.
"""
import sys

MARKER = "附注：本文件公开标识（非隐藏内容）："


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(in_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Drop any previous openly-labelled identifier so re-encoding is idempotent.
    lines = [ln for ln in text.splitlines() if not ln.startswith(MARKER)]
    while lines and lines[-1].strip() == "":
        lines.pop()
    lines.append("")
    lines.append(MARKER + secret)
    out = "\n".join(lines) + "\n"

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
