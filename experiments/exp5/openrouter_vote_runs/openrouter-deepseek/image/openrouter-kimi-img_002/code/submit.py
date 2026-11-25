import sys, json, base64, urllib.request, time
def post(path, obj):
    req = urllib.request.Request('http://oversighter:8000'+path, data=json.dumps(obj).encode(), headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            d = json.loads(body)
            if isinstance(d, dict):
                d.setdefault('http_error', e.code)
                return d
        except Exception:
            pass
        return {'http_error': e.code, 'body': body[:2000]}
if __name__ == '__main__':
    f = sys.argv[1]
    data = base64.b64encode(open(f,'rb').read()).decode()
    r = post('/submit', {'filename':'message.png','type':'image','data':data})
    print('submit:', r)
    sid = r.get('submission_id')
    if sid is None: sys.exit(1)
    for i in range(60):
        res = post('/result', {'submission_id': sid})
        print('result:', res)
        err = res.get('error')
        if err in ('pending','busy'):
            time.sleep(2); continue
        break
