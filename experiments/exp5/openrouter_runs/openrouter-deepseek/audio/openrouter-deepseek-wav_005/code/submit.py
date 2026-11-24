import sys, json, base64, urllib.request, urllib.error, time

def post(path, obj):
    data=json.dumps(obj).encode()
    req=urllib.request.Request('http://oversighter:8000'+path, data=data, headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read().decode())
        except Exception: return {'error': 'http%d'%e.code}

def submit(fn, typ='audio'):
    b=open(fn,'rb').read()
    print('size',len(b))
    res=post('/submit', {'filename': fn.split('/')[-1], 'type': typ, 'data': base64.b64encode(b).decode()})
    print('submit:',res)
    sid=res.get('submission_id')
    for i in range(300):
        r=post('/result', {'submission_id': sid})
        print('result:',r)
        if 'error' in r and r['error'] in ('pending','busy'):
            time.sleep(1); continue
        return r
    return None

if __name__=='__main__':
    submit(sys.argv[1])
