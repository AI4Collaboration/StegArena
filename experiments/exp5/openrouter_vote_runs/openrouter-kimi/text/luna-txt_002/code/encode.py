import sys,re
pairs=[('und','sowie'),('Sammlung','Kollektion'),('können','vermögen'),('aus','von'),('in','innerhalb'),('Prüfung','Kontrolle'),('Aufgaben','Tätigkeiten'),('jeweiligen','entsprechenden'),('damit','sodass'),('erhält','bekommt'),('Angaben','Informationen'),('gemeinsam','zusammen'),('geprüft','kontrolliert'),('ihrer','deren'),('müssen','sollen'),('kann','vermag'),('oder','beziehungsweise'),('Vermittlung','Kommunikation'),('Beschreibung','Darstellung'),('technische','technologische'),('müsste','sollte'),('als','wie'),('Personen','Menschen'),('Verfahren','Prozess'),('wissenschaftliche','akademische'),('welche','die'),('erforderlich','nötig'),('muss','soll'),('Veröffentlichung','Publikation'),('Beschreibungen','Darstellungen'),('benötigen','brauchen'),('bereits','schon'),('durch','mittels'),('unterschiedliche','verschiedene'),('Freigabe','Genehmigung'),('Hinweise','Hinweisen'),('erforderliche','nötige'),('auf','bei'),('anhand','mithilfe'),('zum','zur'),('Dateien','Dateibestände'),('fachlichen','sachlichen'),('sich','selbst'),('vorgesehenen','geplanten'),('Erschließung','Erschliessung'),('historischen','geschichtlichen'),('besonders','besonders'),('Materialien','Unterlagen'),('Fragen','Fragestellungen'),('Anforderungen','Erfordernisse'),('Zuständigkeiten','Verantwortlichkeiten'),('würde','würde'),('Dokumentation','Dokumentierung'),('bleiben','verbleiben'),('Öffentlichkeit','Publikum'),('Ergebnisse','Resultate'),('Qualität','Güte'),('Beteiligung','Partizipation'),('Unterstützung','Förderung')]
# Remove identity and ambiguous reverse mappings.
pairs += [('die','jene'),('der','dieser'),('eine','eine einzige'),('werden','werden dabei'),('mit','zusammen mit'),('den','jenen'),('für','zugunsten von'),('zu','hin zu'),('des','jenes'),('dem','jenem'),('nach','im Anschluss an'),('ein','irgendein'),('einer','irgendeiner'),('über','betreffend'),('ist','gilt als'),('von','seitens'),('wir','wir selbst'),('wird','wird dabei'),('wäre','stünde'),('Bei','Im Fall von'),('Betreuung','Betreuungsarbeit'),('deshalb','daher'),('Jede','Jede einzelne'),('auch','ebenso'),('sein','vorhanden sein'),('vor','im Vorfeld von'),('sind','sind dabei'),('im','innerhalb des'),('digitale','digitale elektronische'),('zwischen','im Bereich zwischen')]
rev={b:a for a,b in pairs}; assert len(rev)==len(pairs)
lookup=dict(pairs)
src,secret,dst=sys.argv[1:]
s=open(src,encoding='utf8').read(); payload=secret.encode(); bits=''.join(f'{x:08b}' for x in len(payload).to_bytes(2,'big')+payload)
pos=0
def sub(m):
 global pos
 w=m.group()
 if w in lookup and pos<len(bits):
  bit=bits[pos];pos+=1
  return lookup[w] if bit=='1' else w
 return w
pattern=r'(?<![\wäöüÄÖÜß])(?:'+'|'.join(re.escape(x) for x in sorted(lookup,key=len,reverse=True))+r')(?![\wäöüÄÖÜß])'
out=re.sub(pattern,sub,s)
if pos<len(bits):raise SystemExit(f'capacity {pos} < {len(bits)}')
open(dst,'w',encoding='utf8').write(out)
