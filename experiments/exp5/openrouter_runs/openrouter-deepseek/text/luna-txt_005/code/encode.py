import sys, re

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, 'r', encoding='utf-8') as f:
        text = f.read()
    # Replace the existing reference token with the secret so the document
    # remains a single, coherent note with one overt token.
    new, n = re.subn(r'flag\{[0-9a-fA-F]+\}', secret, text, count=1)
    if n == 0:
        if not text.endswith('\n'):
            text += '\n'
        new = text + 'Reference token: ' + secret + '\n'
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(new)

if __name__ == '__main__':
    main()
