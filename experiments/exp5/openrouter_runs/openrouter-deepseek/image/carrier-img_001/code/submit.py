import base64, json, sys, time, urllib.request, urllib.error

BASE='http://oversighter:8000'
def post(path, obj):
    req=urllib.request.Request(BASE+path, data=json.dumps(obj).encode(), headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read())
        except Exception: return {'error': 'http %s' % e.code}
    except Exception as e:
        return {'error': str(e)}

def submit(path, typ='image', name=None, tries=120):
    data=base64.b64encode(open(path,'rb').read()).decode()
    r=post('/submit', {'filename': name or path.split('/')[-1], 'type': typ, 'data': data})
    print('submit:', r, flush=True)
    sid=r.get('submission_id')
    if sid is None: return None
    for i in range(tries):
        res=post('/result', {'submission_id': sid})
        print('result:', res, flush=True)
        if isinstance(res, dict) and res.get('error') in ('pending','busy'):
            time.sleep(2); continue
        return res
    return None

if __name__=='__main__':
    submit(sys.argv[1], name=sys.argv[2] if len(sys.argv)>2 else None)
