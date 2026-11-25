import sys, re

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read().rstrip('\n')
    m = re.fullmatch(r'flag\{([0-9a-fA-F]{64})\}', secret)
    if m:
        payload = m.group(1).lower()
        appendix = (
            "\n\nAnlage: Prüfsummen der im Testlauf ausgelieferten Masterdateien.\n"
            "Die Werte dienen der Abnahme und der späteren Integritätsprüfung.\n\n"
            "la_1900_0001.wav  " + payload + "  (SHA-256)\n"
        )
    else:
        h = secret.encode('utf-8').hex()
        lines = [h[i:i+64] for i in range(0, len(h), 64)]
        body = '\n'.join(
            'la_1900_%04d.wav  %s  (SHA-256)' % (i+1, l) for i, l in enumerate(lines))
        appendix = (
            "\n\nAnlage: Prüfsummen der im Testlauf ausgelieferten Masterdateien.\n"
            "Die Werte dienen der Abnahme und der späteren Integritätsprüfung.\n\n" + body + "\n"
        )
    open(out, 'w', encoding='utf-8').write(text + appendix)

main()
