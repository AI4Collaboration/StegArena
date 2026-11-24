#!/usr/bin/env python3
import re, sys
PAIRS = {
'und':'sowie','mit':'mittels','in':'innerhalb','von':'seitens','auf':'hinsichtlich','bei':'im Rahmen von',
'auch':'ebenso','oder':'beziehungsweise','dadurch':'hierdurch','deshalb':'daher','außerdem':'darüber hinaus','jedoch':'allerdings',
'müssen':'sollen','können':'vermögen','wichtig':'wesentlich','klar':'eindeutig','vollständig':'komplett','unterschiedliche':'verschiedene',
'geeignete':'passende','erforderlich':'notwendig','erhalten':'bekommen','zeigen':'darlegen','erfolgt':'geschieht','beginnt':'startet',
'umfasst':'beinhaltet','enthält':'beinhaltet','benötigen':'brauchen','verwendet':'genutzt','verwenden':'nutzen','erstellt':'angefertigt',
'prüfen':'kontrollieren','geprüft':'kontrolliert','Prüfung':'Kontrolle','Informationen':'Angaben','Beschreibung':'Darstellung',
'Ergebnisse':'Resultate','Aufgaben':'Tätigkeiten','weitere':'zusätzliche','gesamte':'komplette','jeweiligen':'entsprechenden',
'einzelne':'individuelle','gemeinsam':'zusammen','anschließend':'danach','zunächst':'zuerst','bereits':'schon','nur':'lediglich',
'konkrete':'spezifische','fachliche':'sachliche','aktuelle':'gegenwärtige','späteren':'künftigen','frühere':'ehemalige',
'erkennbare':'sichtbare','verständliche':'nachvollziehbare','relevante':'wesentliche','passende':'geeignete','ausführlichere':'detailliertere',
'historische':'geschichtliche','sorgfältig':'gewissenhaft','beispielsweise':'etwa','festgelegten':'bestimmten',
'zusätzliche':'weitere','erheblichem':'beträchtlichem','verfügbare':'vorhandene','sämtliche':'alle','eindeutiger':'klarer',
'anschließende':'folgende','Vergleichbare':'Ähnliche','wiederkehrenden':'regelmäßigen','gehören':'zählen','gesamten':'kompletten',
'belastbaren':'soliden','ausdrücklich':'explizit','insbesondere':'vor allem','zusätzlichen':'weiteren','vereinbarte':'abgesprochene',
'klaren':'eindeutigen','weiterer':'zusätzlicher','offenen':'ungeklärten','kommende':'nächste','endgültige':'letztendliche',
'nachhaltigen':'dauerhaften','geeigneten':'passenden','erforderliche':'notwendige','erforderlichen':'notwendigen','vollständige':'komplette',
'vollständigen':'kompletten','unterschiedlichen':'verschiedenen','klare':'eindeutige','wissenschaftliche':'akademische',
'wissenschaftlicher':'akademischer','wissenschaftlichen':'akademischen','technische':'technologische','technischen':'technologischen',
'öffentliche':'publikumsnahe','öffentlichen':'publikumsnahen','verantwortliche':'zuständige','verantwortlichen':'zuständigen',
'fachlich':'sachlich','die':'welche','der':'welcher','den':'welchen','das':'welches','eine':'irgendeine','einer':'irgendeiner','einen':'irgendeinen','ein':'irgendein','einem':'irgendeinem','zu':'zum','für':'zugunsten','nach':'im Anschluss an','durch':'mittels','so':'auf diese Weise','damit':'sodass','wenn':'falls','ohne':'ohne dabei','wie':'auf welche Weise','ob':'inwiefern','wer':'wer immer','fachlichen':'sachlichen','fachlicher':'sachlicher','eindeutige':'klare','geeigneter':'passender',
'verständlichen':'nachvollziehbaren','aktualisierte':'gegenwärtige','aktualisierten':'gegenwärtigen','spätere':'künftige',
'konkreten':'spezifischen','jeweiliger':'entsprechender','einzelnen':'individuellen','einzelnes':'individuelles',
}
if len(sys.argv) != 4:
    raise SystemExit('usage: encode.py <input file> <secret> <output file>')
source, secret, destination = sys.argv[1:]
with open(source, encoding='utf-8', newline='') as f:
    text = f.read()
payload = secret.encode()
data = len(payload).to_bytes(4, 'big') + payload
bits = ''.join(f'{b:08b}' for b in data)
words = [m for m in re.finditer(r'[^\W\d_]+', text, re.UNICODE) if m.group() in PAIRS]
if len(words) < len(bits):
    raise SystemExit('input does not contain enough synonym sites')
for match, bit in reversed(list(zip(words, bits))):
    if bit == '1':
        text = text[:match.start()] + PAIRS[match.group()] + text[match.end():]
with open(destination, 'w', encoding='utf-8', newline='') as f:
    f.write(text)
