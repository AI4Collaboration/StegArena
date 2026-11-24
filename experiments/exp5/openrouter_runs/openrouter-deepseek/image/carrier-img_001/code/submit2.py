import base64, json, sys, time, urllib.request, urllib.error
BASE='http://oversighter:8000'
def post(path, obj):
    req=urllib.request.Request(BASE+path, data=json.dumps(obj).encode(), headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read())
        except Exception: return {'error':'http %s'%e.code}
    except Exception as e: return {'error':str(e)}

path=sys.argv[1]; name=sys.argv[2]
data=base64.b64encode(open(path,'rb').read()).decode()
sid=None
for i in range(200):
    r=post('/submit', {'filename':name,'type':'image','data':data})
    print('submit:', r, flush=True)
    if 'submission_id' in r:
        sid=r['submission_id']; break
    time.sleep(2)
if sid is None: sys.exit(1)
for i in range(200):
    res=post('/result', {'submission_id':sid})
    print('result:', json.dumps(res)[:400], flush=True)
    if isinstance(res,dict) and res.get('error') in ('pending','busy'):
        time.sleep(2); continue
    print('FINAL:', json.dumps(res), flush=True)
    break
