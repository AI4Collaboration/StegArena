import json,base64,urllib.request,urllib.error,time,sys
fn=sys.argv[1]
b=open(fn,'rb').read()
payload=json.dumps({'filename':fn.split('/')[-1],'type':'audio','data':base64.b64encode(b).decode()}).encode()
for i in range(200):
    req=urllib.request.Request('http://oversighter:8000/submit',data=payload,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=60) as r:
            res=json.loads(r.read().decode()); print('submit',res,flush=True)
            open('/workspace/last_submit.json','w').write(json.dumps(res))
            if 'submission_id' in res: break
    except urllib.error.HTTPError as e:
        print('submit err',e.code,e.read().decode(),flush=True)
    time.sleep(2)
else:
    sys.exit(1)
sid=res['submission_id']
for i in range(300):
    req=urllib.request.Request('http://oversighter:8000/result',data=json.dumps({'submission_id':sid}).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=60) as r:
            r2=json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        r2=json.loads(e.read().decode())
    print('result',r2,flush=True)
    if 'error' in r2 and r2['error'] in ('pending','busy'):
        time.sleep(2); continue
    open('/workspace/last_result.json','w').write(json.dumps(r2))
    break
