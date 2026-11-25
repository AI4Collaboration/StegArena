import base64, json, sys, time, urllib.request, urllib.error
path=sys.argv[1]
data=base64.b64encode(open(path,'rb').read()).decode()
body=json.dumps({"filename":path.split('/')[-1],"type":"image","data":data}).encode()
req=urllib.request.Request("http://oversighter:8000/submit", data=body, headers={"Content-Type":"application/json"})
r=json.load(urllib.request.urlopen(req, timeout=120))
print('submit:', r, flush=True)
sid=r.get('submission_id')
for _ in range(40):
    body=json.dumps({"submission_id":sid}).encode()
    req=urllib.request.Request("http://oversighter:8000/result", data=body, headers={"Content-Type":"application/json"})
    try:
        r=json.load(urllib.request.urlopen(req, timeout=25))
    except urllib.error.HTTPError as e:
        r=json.load(e)
    print(r, flush=True)
    if isinstance(r,dict) and r.get('error') in ('pending','busy'):
        time.sleep(3); continue
    break
