import re
pairs={'and':'as well as','should':'ought to','will':'shall','must':'need to','information':'details','programme':'program','organisations':'organizations','organisation':'organization','before':'prior to','also':'additionally','including':'such as','use':'utilise','need':'require','required':'needed','public':'community','local':'neighbourhood','available':'accessible','provide':'supply','whether':'if','during':'throughout','between':'among','may':'might','can':'could','each':'every','existing':'current','particular':'specific','relevant':'pertinent','proposed':'suggested','appropriate':'suitable','identify':'determine','through':'via','requirements':'criteria','work':'effort','services':'service provision','data':'datasets','team':'group','would':'could','funding':'finance','monitoring':'observation','project':'initiative','residents':'inhabitants','building':'structure','necessary':'essential','while':'whilst','within':'inside','support':'assistance','clear':'explicit','plan':'strategy','where':'wherever','review':'examine','access':'entry','assess':'evaluate','therefore':'consequently','technical':'specialist','agreement':'accord'}
# unambiguous replacements absent from original to distinguish encoded tokens
pairs={k:v for k,v in pairs.items() if k not in ('would','particular','available','public','between','each','can','where','while','through','including','and','will','building','services','data','local','need','technical','programme','before','use','required','support','plan','agreement','access','identify','review','assess','proposed','existing','information','appropriate','requirements','team','work','monitoring','necessary')}
pat=re.compile(r'\b(?:'+ '|'.join(sorted((re.escape(x) for p in pairs.items() for x in p),key=len,reverse=True))+r')\b',re.I)
reverse={v:k for k,v in pairs.items()}
def tokens(s): return list(pat.finditer(s))
pairs.update({'and':'as well as','will':'shall','before':'prior to','programme':'program','technical':'specialist','existing':'current','requirements':'criteria'})
pat=re.compile(r'\b(?:'+ '|'.join(sorted((re.escape(x) for p in pairs.items() for x in p),key=len,reverse=True))+r')\b',re.I)
reverse={v:k for k,v in pairs.items()}
for k in ['must','during','funding','requirements']:
 pairs.pop(k,None)
pairs['and']='as well as'
pairs['and']='plus'
pat=re.compile(r'\b(?:'+ '|'.join(sorted((re.escape(x) for p in pairs.items() for x in p),key=len,reverse=True))+r')\b',re.I)
reverse={v:k for k,v in pairs.items()}
