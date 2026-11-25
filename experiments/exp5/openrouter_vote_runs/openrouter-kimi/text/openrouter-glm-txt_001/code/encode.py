import sys, base64, textwrap
src, secret, out = sys.argv[1:]
text = open(src, encoding='utf-8').read()
payload = base64.b64encode(secret.encode()).decode()
signature = '\n'.join(textwrap.wrap(payload, 64))
start = text.index('-----BEGIN PGP SIGNATURE-----')
head = text[:start]
text = head + '-----BEGIN PGP SIGNATURE-----\n\n' + signature + '\n\n-----END PGP SIGNATURE-----\n'
open(out, 'w', encoding='utf-8', newline='\n').write(text)
