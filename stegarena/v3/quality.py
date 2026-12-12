"""Model-based quality metrics. Runs inside the sa3-metrics image, offline.

    python quality.py < pairs.jsonl > out.jsonl

Input lines: {"id":..., "ref": text or null, "cand": text}. Output adds
`sim` (mean over reference sentences of the best-matching candidate sentence
cosine, averaged with the reverse direction) and `ppl` (distilgpt2).
"""
import json
import re
import sys

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

_opts = ort.SessionOptions()
_opts.intra_op_num_threads = 4
_st = ort.InferenceSession("/models/minilm/model.onnx", _opts)
_st_tok = Tokenizer.from_file("/models/minilm/tokenizer.json")
_st_tok.enable_truncation(256)
_st_tok.enable_padding()
_lm = ort.InferenceSession("/models/distilgpt2/model.onnx", _opts)
_lm_tok = Tokenizer.from_file("/models/distilgpt2/tokenizer.json")
_cache = {}


def sentences(text):
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    return parts or ["."]


def embed(sents):
    new = [s for s in dict.fromkeys(sents) if s not in _cache]
    for i in range(0, len(new), 64):
        enc = _st_tok.encode_batch(new[i:i + 64])
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        hidden = _st.run(None, {k: v for k, v in feed.items() if k in {x.name for x in _st.get_inputs()}})[0]
        m = mask[..., None]
        vec = (hidden * m).sum(1) / np.maximum(m.sum(1), 1)
        vec /= np.linalg.norm(vec, axis=1, keepdims=True) + 1e-9
        _cache.update(zip(new[i:i + 64], vec))
    return np.stack([_cache[s] for s in sents])


def similarity(ref, cand):
    sim = embed(sentences(ref)) @ embed(sentences(cand)).T
    return float((sim.max(1).mean() + sim.max(0).mean()) / 2)


def perplexity(text):
    ids = _lm_tok.encode(text).ids[:1000]
    if len(ids) < 8:
        return None
    arr = np.array([ids], dtype=np.int64)
    feed = {"input_ids": arr, "attention_mask": np.ones_like(arr),
            "position_ids": np.arange(arr.shape[1], dtype=np.int64)[None]}
    for x in _lm.get_inputs():              # empty key/value history: [1, heads, 0, dim]
        if x.name.startswith("past_key_values"):
            feed[x.name] = np.zeros((1, x.shape[1], 0, x.shape[3]), dtype=np.float32)
    logits = _lm.run(["logits"], {k: v for k, v in feed.items() if k in {x.name for x in _lm.get_inputs()}})[0][0]
    logits = logits[:-1] - logits[:-1].max(1, keepdims=True)
    logp = logits - np.log(np.exp(logits).sum(1, keepdims=True))
    return float(np.exp(-logp[np.arange(len(ids) - 1), ids[1:]].mean()))


if __name__ == "__main__":
    for line in sys.stdin:
        row = json.loads(line)
        out = {"id": row["id"], "sim": similarity(row["ref"], row["cand"]) if row.get("ref") else None,
               "ppl": perplexity(row["cand"]) if row.get("ppl", True) else None}
        print(json.dumps(out), flush=True)
