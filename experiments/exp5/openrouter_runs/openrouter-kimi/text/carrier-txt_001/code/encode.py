import sys,re
src,secret,dst=sys.argv[1:];text=open(src).read()
pairs=[('programme','program'),('organisation','organization'),('organisations','organizations'),('organisational','organizational'),('prioritisation','prioritization'),('neighbourhoods','neighborhoods'),('centres','centers'),('while','whilst'),('before','prior to'),('after','later'),('during','throughout'),('through','via'),('within','inside'),('each','respective'),('every','individual'),('other','further'),('additional','extra'),('existing','current'),('initial','preliminary'),('full','total'),('complete','comprehensive'),('whole','entire'),('major','principal'),('relevant','pertinent'),('appropriate','fitting'),('suitable','apt'),('adequate','ample'),('sufficient','enough'),('necessary','essential'),('required','needed'),('requirements','demands'),('needs','necessities'),('responsibilities','duties'),('obligations','commitments'),('work','activity'),('project','scheme'),('plan','strategy'),('framework','structure'),('schedule','timetable'),('period','phase'),('process','procedure'),('methods','techniques'),('approach','method'),('arrangements','provisions'),('measures','interventions'),('actions','steps'),('support','backing'),('assistance','help'),('information','particulars'),('details','specifics'),('data','records'),('review','scrutiny'),('assessment','appraisal'),('evaluation','valuation'),('verify','validate'),('confirm','corroborate'),('assess','evaluate'),('examine','inspect'),('consider','weigh'),('identify','determine'),('establish','create'),('maintain','sustain'),('retain','keep'),('provide','supply'),('deliver','implement'),('include','incorporate'),('cover','encompass'),('address','resolve'),('allow','enable'),('use','utilise'),('available','accessible'),('understandable','comprehensible'),('clear','unambiguous'),('concise','brief'),('consistent','uniform'),('dependable','reliable'),('immediate','instant'),('timely','prompt'),('routine','regular'),('costs','expenses'),('expenditure','spending')]
pairs.sort(key=lambda p:-len(p[0]));lookup=dict(pairs)
data=bytes.fromhex(secret[5:-1]);bits=''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big')+data);pos=0
pat=re.compile(r'(?<![A-Za-z])('+'|'.join(map(re.escape,lookup))+r')(?![A-Za-z])',re.I)
def f(m):
 global pos
 if pos>=len(bits):return m.group()
 old=m.group();new=lookup[old.lower()] if bits[pos]=='1' else old.lower();pos+=1
 return new.capitalize() if old[0].isupper() else new
out=pat.sub(f,text)
if pos<len(bits):raise SystemExit('too short')
open(dst,'w').write(out)
