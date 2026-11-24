import sys, json, base64, urllib.request, urllib.error, time, os
def post(path,obj):
    req=urllib.request.Request('http://oversighter:8000'+path,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=120) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read().decode())
        except Exception: return {'error':'http%d'%e.code}
fn=sys.argv[1]
b=open(fn,'rb').read()
res=post('/submit',{'filename':fn.split('/')[-1],'type':'audio','data':base64.b64encode(b).decode()})
open('/workspace/last_submit.json','w').write(json.dumps(res))
print('submit',res,flush=True)
sid=res.get('submission_id')
if sid is None: sys.exit(1)
for i in range(500):
    r=post('/result',{'submission_id':sid})
    print(i,r,flush=True)
    if 'error' in r and r['error'] in ('pending','busy'):
        time.sleep(1); continue
    open('/workspace/last_result.json','w').write(json.dumps(r))
    break
