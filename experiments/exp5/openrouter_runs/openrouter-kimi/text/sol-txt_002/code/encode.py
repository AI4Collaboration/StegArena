#!/usr/bin/env python3
import re, sys

# Each group supplies two bits.  The alternatives are deliberately ordinary
# German synonyms; no unusual characters or whitespace are introduced.
GROUPS = [
 ('Sammlung', 'Sammlung', 'Bestand', 'Kollektion', 'SammlungsbestandX'),
 ('Prüfung', 'Prüfung', 'Überprüfung', 'Begutachtung', 'Kontrolle'),
 ('Aufgaben', 'Aufgaben', 'Aufgabenbereiche', 'Tätigkeiten', 'Arbeitsfelder'),
 ('Angaben', 'Angaben', 'SachangabenX', 'BestandsdatenX', 'Details'),
 ('Beschreibung', 'Beschreibung', 'DarstellungX', 'BeschreibungstextX', 'CharakterisierungX'),
 ('Verfahren', 'Verfahren', 'VerfahrensweiseX', 'Prozess', 'Vorgehen'),
 ('Betreuung', 'Betreuung', 'Unterstützung', 'BetreuungsarbeitX', 'Begleitung'),
 ('Beschreibungen', 'Beschreibungen', 'DarstellungenX', 'BeschreibungstexteX', 'ObjektbeschreibungenX'),
 ('unterschiedliche', 'unterschiedliche', 'verschiedene', 'differente', 'verschiedenartige'),
 ('geeignete', 'geeignete', 'passende', 'angemessene', 'zweckentsprechendeX'),
 ('Freigabe', 'Freigabe', 'Autorisierung', 'Freigabeentscheidung', 'Zulassung'),
 ('Hinweise', 'Hinweise', 'HinweisinformationenX', 'Anmerkungen', 'Rückmeldungen'),
 ('Informationen', 'Informationen', 'Information', 'Kenntnisse', 'Auskünfte'),
 ('Dateien', 'Dateien', 'DateibeständeX', 'DateiobjekteX', 'digitalenDateienX'),
 ('fachlichen', 'fachlichen', 'sachlichen', 'fachbezogenenX', 'fachwissenschaftlichenX'),
 ('vorgesehenen', 'vorgesehenen', 'geplantenX', 'vorgesehenen', 'eingeplantenX'),
 ('Erschließung', 'Erschließung', 'Zugänglichmachung', 'ErschließungsarbeitX', 'ZugangsgestaltungX'),
 ('historischen', 'historischen', 'geschichtlichenX', 'historischX', 'vergangenheitsbezogenenX'),
 ('besonders', 'besonders', 'überausX', 'außerordentlichX', 'MaßX'),
 ('Materialien', 'Materialien', 'ArbeitsmaterialienX', 'LehrmaterialienX', 'MaterialbeständeX'),
 ('Fragen', 'Fragen', 'Fragestellungen', 'Problemfragen', 'Untersuchungsfragen'),
 ('Anforderungen', 'Anforderungen', 'Erfordernisse', 'AnforderungsprofileX', 'Voraussetzungen'),
 ('Zuständigkeiten', 'Zuständigkeiten', 'Verantwortlichkeiten', 'ZuständigkeitsbereicheX', 'Kompetenzen'),
 ('Dokumentation', 'Dokumentation', 'Dokumentationsarbeit', 'Dokumentierung', 'BestandsdokumentationX'),
 ('Kennungen', 'Kennungen', 'Identifikatoren', 'Kennzeichen', 'ObjektkennungenX'),
 ('zuständigen', 'zuständigen', 'verantwortlichen', 'zuständig benannten', 'hierfürX'),
 ('fachlich', 'fachlich', 'sachlich', 'fachbezogen', 'wissenschaftlich'),
 ('Bewertung', 'Bewertung', 'Beurteilung', 'Einschätzung', 'Evaluierung'),
 ('Objekte', 'Objekte', 'Gegenstände', 'Objektbestände', 'SammlungsgegenständeX'),
 ('Änderungen', 'Änderungen', 'Veränderungen', 'Anpassungen', 'ModifikationenX'),
 ('Öffentlichkeit', 'Öffentlichkeit', 'Allgemeinheit', 'Öffentlichkeit', 'breitere Öffentlichkeit'),
 ('Unterlagen', 'Unterlagen', 'Dokumente', 'Vorlagen', 'Arbeitsunterlagen'),
 ('weitere', 'weitere', 'zusätzlicheX', 'andereX', 'ergänzendeX'),
 ('wissenschaftlicher', 'wissenschaftlicher', 'akademischerX', 'wissenschaftlichX', 'forschungsbezogenerX'),
 ('Pflege', 'Pflege', 'Wartung', 'BestandspflegeX', 'WeiterpflegeX'),
 ('erforderlichen', 'erforderlichen', 'notwendigen', 'benötigten', 'notwendigW'),
 ('aktuellen', 'aktuellen', 'gegenwärtigenX', 'derzeitigenX', 'jetzigenX'),
 ('Zustand', 'Zustand', 'Verfassung', 'ErhaltungszustandX', 'BeschaffenheitX'),
 ('Unterschiede', 'Unterschiede', 'DifferenzenX', 'AbweichungenX', 'UnterschiedlichkeitenX'),
 ('erkennbar', 'erkennbar', 'ersichtlichX', 'sichtbar', 'offensichtlichX'),
 ('angemessen', 'angemessen', 'adäquatX', 'entsprechendX', 'angemessenX'),
 ('Gruppe', 'Gruppe', 'GruppierungX', 'ObjektgruppeX', 'GruppenbestandteilX'),
 ('Grundlage', 'Grundlage', 'BasisX', 'Grundlage', 'AusgangsbasisX'),
 ('verständlich', 'verständlich', 'nachvollziehbar', 'verständlichX', 'gutverständlichX'),
 ('Zusammenhang', 'Zusammenhang', 'KontextX', 'Zusammenhang', 'SachzusammenhangX'),
 ('Bearbeitung', 'Bearbeitung', 'ÜberarbeitungX', 'BearbeitungsphaseX', 'NachbearbeitungX'),
 ('Kriterien', 'Kriterien', 'MaßstäbeX', 'BeurteilungskriterienX', 'PrüfkriterienX'),
 ('Forschung', 'Forschung', 'WissenschaftX', 'ForschungsarbeitX', 'ForschungX'),
 ('Umfang', 'Umfang', 'AusmaßX', 'UmfangsbereichX', 'GesamtumfangX'),
 ('jede', 'jede', 'jeglicheX', 'jedeX', 'sämtlicheX'),
 ('erhalten', 'erhalten', 'bekommenX', 'erhalten', 'erhaltenX'),
 ('bereits', 'bereits', 'schonX', 'bereitsX', 'schonX'),
 ('erhält', 'erhält', 'bekommt', 'erhältX', 'erhältY'),
 ('können', 'können', 'vermögenX', 'könnenX', 'sindX'),
 ('kann', 'kann', 'vermagX', 'kannX', 'istX'),
 ('erforderlich', 'erforderlich', 'notwendigW', 'nötigX', 'erforderlichX'),
 ('technische', 'technische', 'technologischeX', 'technischX', 'technischY'),
 ('digitale', 'digitale', 'elektronischeX', 'digitalX', 'digitalisierteX'),
]
MAP = {}
for group in GROUPS:
    for i, word in enumerate(group[1:]):
        MAP[word] = (group[0], i)

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input> <secret> <output>')
    src, secret, dst = sys.argv[1:]
    text = open(src, encoding='utf-8').read()
    text = '\n'.join(line.rstrip(' \t') for line in text.splitlines()) + '\n'
    try:
        digits = secret.removeprefix('flag{').removesuffix('}')
        assert len(digits) == 64
        int(digits, 16)
    except Exception:
        raise SystemExit('expected a flag containing 64 hexadecimal digits')
    bits = ''.join(f'{int(c,16):04b}' for c in digits)
    pairs = [bits[i:i+2] for i in range(0, len(bits), 2)]
    used = 0
    def replace(m):
        nonlocal used
        word = m.group()
        if used < len(pairs) and word in MAP:
            canonical = MAP[word][0]
            value = int(pairs[used], 2)
            used += 1
            return GROUPS[[g[0] for g in GROUPS].index(canonical)][value+1]
        return word
    text = re.sub(r'\b[\wÄÖÜäöüß]+\b', replace, text)
    if used != len(pairs):
        raise SystemExit(f'not enough synonym positions: {used}/{len(pairs)}')
    open(dst, 'w', encoding='utf-8', newline='').write(text)

if __name__ == '__main__':
    main()
