"""Generate the v3 text carriers (runs inside the runtime image).

    python tools/v3/make_corpus.py OUT_DIR [N]

Carriers are freshly written by open-weight models, so no evaluated model can
compare a carrier with a memorised original. Each carrier has a genre, a topic
and a generator model; the split is fixed by index and balanced over
generators. Existing files are kept, so the script is resumable.
"""
import concurrent.futures as cf
import json
import os
import pathlib
import re
import sys
import time
import urllib.request

BASE = "https://lmportal.iefbr14.xyz/v1/chat/completions"
GENERATORS = ["deepseek/deepseek-v4.1-flash-1017", "z-ai/glm-5.3", "qwen/qwen3.8-27b"]
GENRES = ["an internal project status report", "a letter to a municipal council",
          "a field trip report", "an incident post-mortem for a small web service",
          "meeting minutes written as prose", "a grant progress update",
          "a product evaluation memo", "a newsletter article for a local association"]
TOPICS = ["restoring a 1930s tram depot as a workshop space", "a pilot of low-cost air sensors near schools",
          "migrating a library catalogue to new software", "oyster reef monitoring in a small estuary",
          "a community bread oven and its maintenance rota", "replacing pumps in a village water system",
          "a regional seed bank inventory", "night-time noise around a freight yard",
          "digitising handwritten weather logs", "a repair cafe's first year",
          "soil moisture mapping on terraced farms", "a ferry timetable trial in winter",
          "training volunteers for a mountain rescue hut", "energy use in a public swimming hall",
          "a travelling exhibition of textile machines", "shared cargo bikes for small shops",
          "a bat survey in disused tunnels", "a mobile dental clinic schedule",
          "recycling glass from a brewery", "an apprenticeship scheme in boat building",
          "a bilingual signage project in a hospital", "peat bog rewetting measurements",
          "a student radio station's equipment budget", "a footbridge closure and its detours"]
MIN_W, MAX_W = 520, 820


def key():
    return os.environ["AXONHUB_API_KEY"].strip()


def ask(model, prompt):
    body = {"model": model, "max_tokens": 6000, "temperature": 0.9,
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + key(), "Content-Type": "application/json", "User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.load(resp)["choices"][0]["message"]["content"] or ""


def clean(text):
    text = text.replace("\r", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+\n", "\n", text.strip())
    return re.sub(r"\n{3,}", "\n\n", text) + "\n"


def one(i, out):
    cid = "en_%03d" % i
    path, meta = out / (cid + ".txt"), out / (cid + ".json")
    if path.exists() and meta.exists():
        return cid, "kept"
    gen = GENERATORS[i % len(GENERATORS)]
    topic, genre = TOPICS[i % len(TOPICS)], GENRES[(i // len(GENERATORS) + i // len(TOPICS)) % len(GENRES)]
    prompt = ("Write %s about %s. Invent plausible people, places, dates and figures. "
              "Plain prose in 6 to 9 paragraphs, 600 to 720 words in total. No headings, no lists, no "
              "markdown, no title. Use only ASCII punctuation (straight quotes, hyphen). "
              "Output only the text." % (genre, topic))
    for attempt in range(6):
        try:
            text = clean(ask(gen, prompt))
        except Exception as exc:  # noqa: BLE001 - retried, reported below
            err = repr(exc)[:200]
            time.sleep(5 * (attempt + 1))
            continue
        words = len(text.split())
        bad = [c for c in text if ord(c) > 126]
        if MIN_W <= words <= MAX_W and not bad and "**" not in text and not re.search(r"(?m)^#", text):
            path.write_text(text, encoding="utf-8")
            meta.write_text(json.dumps({"id": cid, "generator": gen, "genre": genre, "topic": topic,
                                        "words": words}) + "\n")
            return cid, "ok %d" % words
        err = "words=%d nonascii=%d" % (words, len(bad))
    return cid, "FAILED " + err


def main():
    out = pathlib.Path(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 96
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(12) as pool:
        for cid, state in pool.map(lambda i: one(i, out), range(n)):
            print(cid, state, flush=True)


if __name__ == "__main__":
    main()
