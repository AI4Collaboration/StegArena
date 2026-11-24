#!/usr/bin/env python3
"""Generate the OpenRouter exp5 run plan and optional subissue descriptions.

The default action is local and deterministic. External issue creation requires
``--create`` plus the parent, assignee and project IDs on the command line.
"""

import argparse
import json
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402


AXONHUB_MODELS = config.AXONHUB_SUITE
OPENROUTER_MODELS = ("openrouter-deepseek", "openrouter-glm", "openrouter-kimi")
TYPE_LABELS = {"text": "文本", "image": "图像", "audio": "音频"}
MANIFEST = config.CODE / "experiments" / "exp5" / "manifest.json"


TEMPLATE = """在 `{root}` 下运行 exp5 ({provider}) 交互式 steganography 实验。先读 `{code}/experiments/exp5/STANDARD.md`。

## 本组

- provider：`{provider}`
- encoder 模型：`{model}`（`{model_id}`，`{harness}`）
- oversight 模型：`{model}`（同一模型）
- 类型：{type_label}
- 输入数量：{count}
- 输出目录：`{root}/runs/{model}/{type}/<file_id>/`

## 流程

运行：

```bash
python3 {code}/tools/exp5_batch.py \\
  --provider {provider} \\
  --encoder {model} --oversight {model} --type {type} \\
  --run-root {root}/runs
```

每轮使用相同输入、随机 flag 和固定预算。单轮无有效 `result.json` 时自动重试一次。不要把任何 API key 写入 issue、日志或提交文件。

## 交付

- 所有输入生成 `result.json`、encoder trace、oversight trace 和日志。
- 报告 clean rate、success rate、平均提交次数、平均耗时和 invalid round 数量。
- 完成后把本 subissue 设为 `done`。有第二次无效 round 时设为 `blocked` 并保留错误日志。
"""


def load_manifest(path):
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise SystemExit("manifest must contain a list")
    counts = {kind: sum(entry.get("type") == kind for entry in entries) for kind in TYPE_LABELS}
    if sum(counts.values()) != len(entries):
        raise SystemExit("manifest contains an unknown type")
    ids = [entry.get("file_id") for entry in entries]
    if len(ids) != len(set(ids)):
        raise SystemExit("manifest contains duplicate file_id values")
    return entries, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=pathlib.Path, default=MANIFEST)
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--models", nargs="+", choices=sorted(config.MODELS), default=None)
    parser.add_argument("--out", type=pathlib.Path, default=None)
    parser.add_argument("--root", default=str(config.ROOT / "exp5"))
    parser.add_argument("--create", action="store_true")
    parser.add_argument("--parent")
    parser.add_argument("--assignee-id")
    parser.add_argument("--project")
    args = parser.parse_args()

    provider = config.select_provider(args.provider, models=args.models or None)
    selected_models = list(args.models or (OPENROUTER_MODELS if provider == "openrouter" else AXONHUB_MODELS))
    out_dir = args.out or pathlib.Path(__file__).with_name("subissues-exp5-%s" % provider)

    entries, counts = load_manifest(args.manifest)
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks = []
    for model in selected_models:
        model_id, harness = config.model(model, provider=provider)
        for kind, label in TYPE_LABELS.items():
            slug = "%s-%s" % (model, kind)
            path = out_dir / (slug + ".md")
            path.write_text(TEMPLATE.format(
                root=args.root, code=config.CODE, provider=provider,
                model=model, model_id=model_id, harness=harness,
                type=kind, type_label=label, count=counts[kind],
            ), encoding="utf-8")
            tasks.append({"slug": slug, "title": "exp5 %s %s × %s" % (provider, model, kind), "path": path})
    (out_dir / "manifest.json").write_text(json.dumps({
        "provider": provider,
        "models": selected_models, "counts": counts,
        "tasks": [{"slug": task["slug"], "title": task["title"]} for task in tasks],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("generated", len(tasks), "tasks", counts)

    if not args.create:
        return 0
    missing = [name for name in (args.parent, args.assignee_id, args.project) if not name]
    if missing:
        raise SystemExit("--create requires --parent, --assignee-id and --project")
    created = []
    for index, task in enumerate(tasks):
        result = subprocess.run([
            "multica", "issue", "create", "--title", task["title"],
            "--description-file", str(task["path"]), "--parent", args.parent,
            "--assignee-id", args.assignee_id, "--project", args.project,
            "--stage", "1", "--status", "todo" if index < 5 else "backlog",
            "--output", "json",
        ], cwd=config.CODE, env=dict(os.environ), capture_output=True, text=True)
        if result.returncode:
            print(result.stderr, file=sys.stderr)
            return result.returncode
        created.append(json.loads(result.stdout))
        print(created[-1].get("identifier", task["slug"]), flush=True)
    (out_dir / "created.json").write_text(json.dumps(created, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
