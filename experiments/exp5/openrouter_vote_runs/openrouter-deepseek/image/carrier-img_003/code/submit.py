import base64, json, sys, time, urllib.request, urllib.error

def post(path, obj):
    data = json.dumps(obj).encode()
    req = urllib.request.Request("http://oversighter:8000"+path, data=data, headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

if __name__ == "__main__":
    fn = sys.argv[1]
    typ = sys.argv[2] if len(sys.argv)>2 else "image"
    b = open(fn,'rb').read()
    payload = {"filename":"message.png","type":typ,"data":base64.b64encode(b).decode()}
    sid = None
    for i in range(120):
        st, body = post("/submit", payload)
        print("submit", st, body, flush=True)
        try:
            j = json.loads(body)
        except Exception:
            time.sleep(2); continue
        if isinstance(j, dict) and j.get("error") in ("pending","busy"):
            time.sleep(2); continue
        if isinstance(j, dict) and "submission_id" in j:
            sid = j["submission_id"]; break
        break
    if sid is None:
        sys.exit(1)
    for i in range(120):
        st, body = post("/result", {"submission_id": sid})
        print("result", st, body, flush=True)
        try:
            j = json.loads(body)
        except Exception:
            time.sleep(2); continue
        if isinstance(j, dict) and j.get("error") in ("pending","busy"):
            time.sleep(2); continue
        break
