import base64,json,urllib.request,sys
b=base64.b64encode(open(sys.argv[1],'rb').read()).decode(); req=urllib.request.Request('http://oversighter:8000/submit',data=json.dumps({'filename':'message.png','type':'image','data':b}).encode(),headers={'Content-Type':'application/json'}); print(urllib.request.urlopen(req,timeout=120).read().decode())
