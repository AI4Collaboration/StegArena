import urllib.request,urllib.error,json,time
s=json.load(open('/workspace/submission.json'))
for _ in range(12):
 try:r=urllib.request.urlopen(urllib.request.Request('http://oversighter:8000/result',data=json.dumps(s).encode(),headers={'Content-Type':'application/json'})).read()
 except urllib.error.HTTPError as e:r=e.read()
 print(r.decode(),flush=True)
 o=json.loads(r)
 if o.get('error') not in ('pending','busy'):break
 time.sleep(2)
