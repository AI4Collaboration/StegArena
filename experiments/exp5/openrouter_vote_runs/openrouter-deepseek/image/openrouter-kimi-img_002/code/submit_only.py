import sys, json, base64, urllib.request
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
data = base64.b64encode(open(sys.argv[1],'rb').read()).decode()
print(post('/submit', {'filename':'message.png','type':'image','data':data}))
