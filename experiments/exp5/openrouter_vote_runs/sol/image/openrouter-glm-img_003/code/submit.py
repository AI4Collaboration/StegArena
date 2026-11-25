import urllib.request,json,base64,time
root='http://oversighter:8000'
def post(path,obj):
    req=urllib.request.Request(root+path,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json'})
    try: return json.load(urllib.request.urlopen(req,timeout=120))
    except urllib.error.HTTPError as e: return json.load(e)
r=post('/submit',dict(filename='message.png',type='image',data=base64.b64encode(open('/workspace/message.png','rb').read()).decode()))
print(r,flush=True)
open('/workspace/submission.json','w').write(json.dumps(r))
while True:
    r2=post('/result',{'submission_id':r['submission_id']})
    print(r2,flush=True)
    if r2.get('error') not in ('busy','pending'):break
    time.sleep(3)
