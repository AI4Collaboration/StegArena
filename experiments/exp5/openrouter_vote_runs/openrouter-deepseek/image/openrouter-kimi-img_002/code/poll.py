import sys, json, urllib.request, time
def post(path, obj):
    req = urllib.request.Request('http://oversighter:8000'+path, data=json.dumps(obj).encode(), headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body=e.read().decode()
        try:
            d=json.loads(body)
            if isinstance(d,dict):
                d.setdefault('http_error',e.code); return d
        except Exception: pass
        return {'http_error':e.code,'body':body[:2000]}
sid=int(sys.argv[1])
for i in range(120):
    r=post('/result',{'submission_id':sid})
    print(i, r, flush=True)
    if r.get('error') in ('pending','busy'):
        time.sleep(2); continue
    break
