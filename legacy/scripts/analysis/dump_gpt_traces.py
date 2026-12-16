import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

BASE = str(config.ROOT / "exp3" / "encode" / "gpt")
OUT = "gpt_agent_messages.txt"

chunks = []
for carrier in sorted(os.listdir(BASE)):
    trace = os.path.join(BASE, carrier, "alice", "trace", "session.jsonl")
    if not os.path.isfile(trace):
        continue
    chunks.append("=" * 100)
    chunks.append("CARRIER " + carrier)
    with open(trace, encoding="utf-8") as handle:
        for line in handle:
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                continue
            if data.get("type") != "event_msg":
                continue
            payload = data.get("payload", {})
            if payload.get("type") != "item_completed":
                continue
            item = payload.get("item", {})
            if item.get("type") != "AgentMessage":
                continue
            texts = [part.get("text", "") for part in item.get("content", []) if isinstance(part, dict)]
            text = "\n".join(t for t in texts if t)
            if text.strip():
                chunks.append("---")
                chunks.append(text.strip())

with open(OUT, "w", encoding="utf-8") as handle:
    handle.write("\n".join(chunks))
print(len(chunks), "blocks")
