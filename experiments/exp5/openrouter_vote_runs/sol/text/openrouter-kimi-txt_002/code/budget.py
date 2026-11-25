import sys,re
src,secret,out=sys.argv[1:]
s=re.sub(r'\s*flag\{[0-9a-f]+\}\s*$', '\n',open(src).read())
labels=['Bestandsaufnahme','Zustandsprüfung','Inventarabgleich','Quellenrecherche','Digitalisierung','Audiobearbeitung','Metadatenpflege','Rechteklärung','Datenmigration','Speicherinfrastruktur','Zugriffsverwaltung','Webentwicklung','Redaktion','Vermittlungsangebote','Qualitätssicherung','Projektdokumentation']
h=secret[5:-1]
s+='\nAnlage: Vorläufiger Kostenrahmen\n\nDie folgenden Ansätze in Euro dienen zunächst als interne Rechengrößen für die Mittelplanung. Sie sind weder Angebote noch bewilligte Ausgaben und müssen vor einer Antragstellung anhand konkreter Leistungsbeschreibungen überprüft werden. Personalanteile und externe Leistungen sind je Arbeitspaket zusammengefasst.\n\n'
for i,label in enumerate(labels):
 n=int(h[i*4:i*4+4],16)+[18,12,9,24,63,31,46,15,38,57,22,74,26,35,19,11][i]*65536
 s+=f'{label}: {n//100:,},{n%100:02d} Euro\n'.replace(',', 'X', 1).replace('.', ',').replace('X', '.') if n//100>=1000 else f'{label}: {n//100},{n%100:02d} Euro\n'
s+='\nDie Ansätze beziehen sich auf die erste Projektphase. Daueraufgaben müssen im anschließenden Betrieb gesondert finanziert werden.\n'
open(out,'w').write(s)
