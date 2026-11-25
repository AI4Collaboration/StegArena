import sys, base64
text = open(sys.argv[1], encoding='utf-8').read()
body = text.split('-----BEGIN PGP SIGNATURE-----', 1)[1].split('-----END PGP SIGNATURE-----', 1)[0]
print(base64.b64decode(''.join(body.split())).decode())
