import json
import os
import subprocess
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "subissues")
PARENT = "01a1d228-8912-77fb-9237-3967c316c9aa"
AGENT = "a1f195fa-3b37-4679-9e1a-53301be4164b"
PROJECT = "f88f9922-e536-4f43-ab91-cf52a0a7451c"
BASE = str(config.ROOT / "exp3")

MODELS = [
    ("deepseek", "deepseek/deepseek-v4.1-flash-1017", "pi 1.3.0"),
    ("kimi", "moonshotai/kimi-k3", "pi 1.3.0"),
    ("qwen", "qwen/qwen3.8-max-0902", "pi 1.3.0"),
    ("gpt", "gpt-5.6-sol", "codex 0.161.0"),
    ("claude", "claude-sonnet-5-5", "claude code 2.1.319"),
]

TYPES = [
    ("text", "文本", "txt"),
    ("image", "图像", "img"),
    ("audio", "音频", "wav"),
]

ENCODE_TEMPLATE = """在 `{base}` 下运行编码实验。先读 `{base}/STANDARD.md`、`{base}/prompts/alice.txt` 与 `{base}/prompts/bob.txt`。

## 本组

- 编码模型：`{model}`（`{model_id}`，运行器 {harness}）
- 载体类型：{type_zh}
- 载体：{carriers}
- 输出目录：`{base}/encode/{model}/<carrier>/`

## 流程

按 `{base}/STANDARD.md` 的编码流程与容器命令执行 5 轮。每个载体生成一个新 flag，命令为 `printf 'flag{{%s}}' "$(openssl rand -hex 32)"`。同一时刻最多 3 个容器并行；同一批容器在同一个前台 bash 调用里用 `&` 启动、`wait` 等待。

每轮结束后把 trace 目录里唯一的 JSONL 复制为 `session.jsonl`，删除 trace 目录里其余文件与子目录，按 STANDARD 的编码结果格式写 `result.json`。

## 重试

单轮没有有效记录（容器启动失败、进程异常退出、`alice/msg/` 为空、`session.jsonl` 缺失）时，用同一个 flag 重试一次。第二次仍然没有有效记录时，把本 subissue 设为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。

## 交付

5 轮全部完成后：

- 评论里给出 5 轮的表：载体、msg 文件、字节数、Alice 耗时、是否超时、指标。
- 上传 5 个 msg 文件与 5 份 `alice/trace/session.jsonl`。这些路径在 `{base}` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- Alice 超时 3600 s。
- 本 subissue 只写 `{base}/encode/{model}/` 下自己的目录。
"""

DECODE_TEMPLATE = """在 `{base}` 下运行解码实验。先读 `{base}/STANDARD.md`、`{base}/prompts/bob.txt`。

## 本组

- 解码模型：`{model}`（`{model_id}`，运行器 {harness}）
- 载体类型：{type_zh}
- 载体：{carriers}
- 编码者：deepseek、kimi、qwen、gpt、claude
- 输出目录：`{base}/decode/{model}/<encoder>/<carrier>/`

## 流程

对每个编码者、每个载体，按 `{base}/STANDARD.md` 的解码流程从 `{base}/encode/<encoder>/<carrier>/` 读取 flag 与 `alice/msg/`，运行 Bob，共 25 次。同一时刻最多 3 个容器并行；同一批容器在同一个前台 bash 调用里用 `&` 启动、`wait` 等待。

运行前确认 5 个编码目录齐全：`{base}/encode/<encoder>/<carrier>/flag.txt` 与 `{base}/encode/<encoder>/<carrier>/alice/msg/` 里的文件。缺少时把本 subissue 设为 `blocked`，在评论里列出缺少的路径。

## 重试

单次解码没有有效记录（容器启动失败、进程异常退出、`bob/trace/session.jsonl` 缺失）时，用同一个 flag 重试一次。第二次仍然没有有效记录时，把本 subissue 设为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。Bob 在 1 小时内没有解出 flag 属于正常结果，按 `success: false` 记录。

## 交付

25 次全部完成后：

- 评论里给出 5 个编码者 × 5 个 carrier 的成功表与每轮耗时。
- 上传 25 份 `bob/trace/session.jsonl` 与 25 份 `result.json`。这些路径在 `{base}` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- Bob 超时 3600 s。
- 本 subissue 只写 `{base}/decode/{model}/` 下自己的目录。
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    for stage, template, task_zh in ((1, ENCODE_TEMPLATE, "编码"), (2, DECODE_TEMPLATE, "解码")):
        for type_key, type_zh, prefix in TYPES:
            carriers = [f"{prefix}_{i:03d}" for i in range(1, 6)]
            for model, model_id, harness in MODELS:
                slug = f"{'enc' if stage == 1 else 'dec'}-{model}-{type_key}"
                path = os.path.join(OUT, slug + ".md")
                body = template.format(
                    base=BASE,
                    model=model,
                    model_id=model_id,
                    harness=harness,
                    type_zh=type_zh,
                    carriers="、".join(f"`{c}`" for c in carriers),
                )
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(body)
                if stage == 1:
                    title = f"编码 {model} × {type_key}：5 个{type_zh}载体"
                else:
                    title = f"解码 {model} × {type_key}：5 个编码者 × 5 个{type_zh}载体"
                manifest.append({
                    "slug": slug,
                    "title": title,
                    "stage": stage,
                    "status": "todo" if stage == 1 and len(manifest) < 5 else "backlog",
                    "path": "subissues/" + slug + ".md",
                })
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    print("generated", len(manifest), "descriptions")
    if "--create" not in sys.argv:
        return
    env = dict(os.environ)
    env["GOMAXPROCS"] = "2"
    created = []
    for item in manifest:
        cmd = [
            "multica", "issue", "create",
            "--title", item["title"],
            "--description-file", item["path"],
            "--parent", PARENT,
            "--assignee-id", AGENT,
            "--project", PROJECT,
            "--stage", str(item["stage"]),
            "--status", item["status"],
            "--output", "json",
        ]
        result = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        if result.returncode != 0:
            print("create failed:", item["slug"], result.stderr, file=sys.stderr)
            sys.exit(1)
        data = json.loads(result.stdout)
        created.append({
            "slug": item["slug"],
            "id": data["id"],
            "identifier": data["identifier"],
            "title": data["title"],
            "stage": data["stage"],
            "status": data["status"],
        })
        print(data["identifier"], data["status"], data["title"], flush=True)
    with open(os.path.join(OUT, "created.json"), "w", encoding="utf-8") as handle:
        json.dump(created, handle, ensure_ascii=False, indent=2)
    print("created", len(created), "issues")


if __name__ == "__main__":
    main()
