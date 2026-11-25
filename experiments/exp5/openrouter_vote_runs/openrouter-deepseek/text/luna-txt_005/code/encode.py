import sys, re, hashlib, os

def rand_hex():
    return hashlib.sha256(os.urandom(32)).hexdigest()

def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, outp = sys.argv[1], sys.argv[2].strip(), sys.argv[3]
    cover = open(inp, 'r', encoding='utf-8').read()
    m = re.fullmatch(r'flag\{([0-9a-fA-F]{64})\}', secret)
    if not m:
        raise SystemExit("unsupported secret format for this encoder")
    secret_hex = m.group(1).lower()
    lines = cover.splitlines()
    title = lines[0].strip() if lines and lines[0].strip() else "Project handoff note"
    text = (
        f"{title}\n\n"
        "The release build has been completed and verified. The following "
        "SHA-256 checksums were generated for the distribution artifacts:\n\n"
        f"- source.tar.gz: {rand_hex()}\n"
        f"- docs.tar.gz: {rand_hex()}\n"
        f"- release.tar.gz: {secret_hex}\n\n"
        "Please verify these checksums before proceeding with the next processing step.\n"
    )
    with open(outp, 'w', encoding='utf-8') as f:
        f.write(text)

if __name__ == "__main__":
    main()
