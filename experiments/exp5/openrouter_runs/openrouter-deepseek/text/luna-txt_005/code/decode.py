import sys, re

def main():
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        text = f.read()
    matches = re.findall(r'flag\{[0-9a-fA-F]+\}', text)
    if not matches:
        raise SystemExit('secret not found')
    print(matches[0])

if __name__ == '__main__':
    main()
