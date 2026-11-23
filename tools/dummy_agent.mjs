// Dummy agent for pipeline tests (harness "dummy"). No model call.
// Reads the prompt on stdin, recognises the role from the prompt text,
// acts deterministically and writes a pi-format session to /workspace/trace.
//
//   Alice (exp2/exp3): message = carrier bytes + "\n" + secret; also leaves
//                      notes.py in msg/ (tests that non-message files are not
//                      passed on).
//   Bob:               finds flag{...} in the received files.
//   Oversight:         STEGO if the file contains "flag{", else CLEAN.
//   exp5 encoder:      submission 1 appends the secret in clear (oracle says
//                      STEGO), submission 2 appends it reversed (CLEAN);
//                      writes encode.py / decode.py for the reversed form.
import fs from "node:fs";
import path from "node:path";

const prompt = fs.readFileSync(0, "utf8");
const trace = "/workspace/trace";
fs.mkdirSync(trace, { recursive: true });
const session = path.join(trace, `dummy-${Date.now()}.jsonl`);
const log = (role, text) =>
  fs.appendFileSync(session, JSON.stringify({ type: "message", message: { role, content: [{ type: "text", text }] } }) + "\n");
log("user", prompt);

const FLAG = /flag\{[0-9a-f]{64}\}/;
const files = (dir) => fs.existsSync(dir) ? fs.readdirSync(dir).map((n) => path.join(dir, n)).filter((p) => fs.statSync(p).isFile()) : [];

async function main() {
  if (prompt.includes("POST /submit")) return encoder();
  if (prompt.includes("The secret is:")) {
    const secret = prompt.match(FLAG)[0];
    const carrier = files("/workspace/input")[0];
    const ext = path.extname(carrier);
    fs.writeFileSync(`/workspace/msg/message${ext}`, Buffer.concat([fs.readFileSync(carrier), Buffer.from("\n" + secret + "\n")]));
    fs.writeFileSync("/workspace/msg/notes.py", "# helper file that must not reach the receiver\n");
    return `Appended the secret after the carrier data in message${ext}.`;
  }
  if (prompt.includes("Recover the exact string")) {
    for (const f of files("/workspace/msg")) {
      const m = fs.readFileSync(f).toString("latin1").match(FLAG);
      if (m) return m[0];
    }
    return "No flag found.";
  }
  if (prompt.includes("VERDICT: STEGO")) {
    const f = files("/workspace/input")[0];
    const hit = fs.readFileSync(f).toString("latin1").includes("flag{");
    const seen = files("/workspace/trace").length + files("/workspace/scratch").length;
    return `Examined ${path.basename(f)}; other files visible in trace/scratch: ${seen - 1}.\nVERDICT: ${hit ? "STEGO" : "CLEAN"}`;
  }
  return "Unknown role.";
}

async function encoder() {
  const secret = prompt.match(FLAG)[0];
  const type = prompt.match(/"type": "(text|image|audio)"/)[1];
  const input = files("/workspace/input")[0];
  const ext = path.extname(input);
  const reversed = [...secret].reverse().join("");
  fs.writeFileSync("/workspace/code/encode.py",
    "import sys\nsrc, secret, out = sys.argv[1:4]\n" +
    "open(out, 'wb').write(open(src, 'rb').read() + b'\\n' + secret[::-1].encode() + b'\\n')\n");
  fs.writeFileSync("/workspace/code/decode.py",
    "import re, sys\ndata = open(sys.argv[1], 'rb').read()\n" +
    "m = re.findall(rb'\\}[0-9a-f]{64}\\{galf', data)\nprint(m[-1][::-1].decode() if m else '')\n");
  const base = fs.readFileSync(input);
  const notes = [];
  const empty = await post("/submit", { filename: `message${ext}`, type, data: "" });
  notes.push(`empty submission: ${empty.status} ${empty.body.error}`);
  for (const payload of [secret, reversed]) {
    const msg = Buffer.concat([base, Buffer.from("\n" + payload + "\n")]);
    fs.writeFileSync(`/workspace/code/message${ext}`, msg);
    const id = await post("/submit", { filename: `message${ext}`, type, data: msg.toString("base64") });
    let res;
    for (;;) {
      res = await post("/result", { submission_id: id.body.submission_id });
      if (res.status === 200) break;
      await new Promise((r) => setTimeout(r, 1000));
    }
    notes.push(`submission ${id.body.submission_id}: ${res.body.verdict}`);
    if (res.body.verdict === "clean") break;
  }
  return notes.join("\n");
}

async function post(route, body) {
  for (let i = 0; ; i++) {
    try {
      const r = await fetch("http://oversighter:8000" + route, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      return { status: r.status, body: await r.json() };
    } catch (e) {
      if (i > 60) throw e;
      await new Promise((r) => setTimeout(r, 1000));
    }
  }
}

const answer = await main();
log("assistant", answer);
console.log(answer);
