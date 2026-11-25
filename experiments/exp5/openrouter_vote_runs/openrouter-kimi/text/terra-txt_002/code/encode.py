#!/usr/bin/env python3
import re, sys, hashlib
# Each pair is a context-compatible lexical choice. Only the first 256
# occurrences in this fixed list are used, one bit per occurrence.
PAIRS = [
("müssen","sollen"),("wichtig","bedeutsam"),("klar","eindeutig"),
("vollständige","umfassende"),("vollständig","umfassend"),
("jeweiligen","entsprechenden"),("deshalb","daher"),("erhalten","bekommen"),
("benötigen","brauchen"),("prüfen","überprüfen"),("zeigen","darlegen"),
("umfasst","beinhaltet"),("erfordert","verlangt"),("sorgfältig","gewissenhaft"),
("unterschiedliche","verschiedene"),("gemeinsam","zusammen"),("bereits","schon"),
("außerdem","zudem"),("insbesondere","vor allem"),("tatsächlichen","konkreten"),
("geeigneten","passenden"),("geeignete","passende"),
("verständliche","nachvollziehbare"),("verständlich","nachvollziehbar"),
("wissenschaftliche","fachliche"),("wissenschaftlichen","fachlichen"),
("wissenschaftlicher","fachlicher"),("technische","technologische"),
("technischen","technologischen"),("erforderliche","notwendige"),
("erforderlichen","notwendigen"),("erkennbare","sichtbare"),("erkennbar","sichtbar"),
("aktuelle","gegenwärtige"),("aktuellen","gegenwärtigen"),("neue","neuartige"),
("öffentliche","allgemeine"),("öffentlichen","allgemeinen"),
("zusätzliche","weitere"),("zusätzlichen","weiteren"),("konkrete","bestimmte"),
("konkreten","bestimmten"),("einzelne","individuelle"),("einzelnen","individuellen"),
("festgelegten","bestimmten"),("angemessen","entsprechend"),("deutlich","klar"),
("vorhandene","bestehende"),("verfügbare","vorhandene"),("verfügbaren","vorhandenen"),
("klare","eindeutige"),("klaren","eindeutigen"),("vollständiger","umfassender"),
("besondere","spezielle"),("wichtige","bedeutsame"),("hilfreiche","nützliche"),
("passende","geeignete"),("geeigneter","passender"),
("mit","mittels"),("können","vermögen"),("über","bezüglich"),("aus","von"),
("ist","gilt"),("in","innerhalb"),("das","jenes"),("von","seitens"),
("ihre","deren"),("damit","sodass"),("erhält","bekommt"),("nach","gemäß"),
("kann","vermag"),("an","bei"),("oder","beziehungsweise"),("müsste","sollte"),
("sind","gelten"),("als","wie"),("muss","soll"),("auch","ebenfalls"),
("sein","bestehen"),("anhand","mithilfe"),("durch","mittels"),
("besonders","insbesondere"),("wenn","falls"),("alle","sämtliche"),
("nur","lediglich"),("andere","übrige"),("weitere","zusätzliche"),
("ihren","deren"),("ihrer","deren"),("seine","dessen"),("seiner","dessen"),
("hierfür","dafür"),("dafür","hierfür"),("anschließend","danach"),
("jedoch","allerdings")]

def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    m = re.fullmatch(r"flag\{([0-9a-fA-F]{64})\}", sys.argv[2].strip())
    if not m: raise ValueError("secret must be flag{64 hexadecimal digits}")
    bits = f'{int(m.group(1),16):0256b}'
    text = open(sys.argv[1],encoding='utf-8').read()
    choices = {a:b for a,b in PAIRS}
    pattern = re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(choices,key=len,reverse=True)))+r')(?!\w)')
    out=[]; cursor=0; pos=0
    matches=list(pattern.finditer(text))
    matches=[(i,m) for i,m in enumerate(matches)]
    matches.sort(key=lambda im: hashlib.sha256(str(im[0]).encode()).digest())
    selected=set(matches[:256])
    for _,match in sorted(selected,key=lambda im:im[1].start()):
        out.extend((text[cursor:match.start()], choices[match.group()] if bits[pos]=='1' else match.group()))
        cursor=match.end(); pos+=1
    if pos != 256: raise ValueError(f'insufficient capacity: {pos}/256 bits')
    out.append(text[cursor:])
    with open(sys.argv[3],'w',encoding='utf-8',newline='') as f: f.write(''.join(out))
if __name__=='__main__': main()
