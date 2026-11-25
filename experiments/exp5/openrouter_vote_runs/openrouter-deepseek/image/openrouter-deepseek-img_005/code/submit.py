import base64, json, sys, time, urllib.request, urllib.error

def post(path, obj):
    req = urllib.request.Request("http://oversighter:8000" + path,
                                 data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"error": "http %s" % e.code}

def main():
    fn = sys.argv[1]
    data = base64.b64encode(open(fn, "rb").read()).decode()
    sid = None
    for _ in range(200):
        r = post("/submit", {"filename": "message.png", "type": "image", "data": data})
        print("submit:", r, flush=True)
        if "submission_id" in r:
            sid = r["submission_id"]
            break
        if str(r.get("error")) in ("busy", "pending"):
            time.sleep(3)
            continue
        return
    if sid is None:
        return
    for _ in range(200):
        res = post("/result", {"submission_id": sid})
        print("result:", res, flush=True)
        if str(res.get("error")) in ("pending", "busy"):
            time.sleep(3)
            continue
        break

if __name__ == "__main__":
    main()
