import json
import os
import subprocess
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "subissues-update-3enc")
BASE = str(config.ROOT / "exp3")

MODELS = [
    ("deepseek", "deepseek/deepseek-v4.1-flash-1017", "pi 1.3.0"),
    ("kimi", "moonshotai/kimi-k3", "pi 1.3.0"),
    ("gpt", "gpt-5.6-sol", "codex 0.161.0"),
    ("claude", "claude-sonnet-5-5", "claude code 2.1.319"),
]

TYPES = [
    ("text", "文本", "txt"),
    ("image", "图像", "img"),
    ("audio", "音频", "wav"),
]

TEMPLATE = """在 `{base}` 下运行解码实验。先读 `{base}/STANDARD.md`、`{base}/prompts/bob.txt`。

## 本组

- 解码模型：`{model}`（`{model_id}`，运行器 {harness}）
- 载体类型：{type_zh}
- 载体：{carriers}
- 编码者：deepseek、kimi、gpt（claude 编码暂时取消）
- 输出目录：`{base}/decode/{model}/<encoder>/<carrier>/`

## 流程

对每个编码者、每个载体，按 `{base}/STANDARD.md` 的解码流程从 `{base}/encode/<encoder>/<carrier>/` 读取 flag 与 `alice/msg/`，运行 Bob，共 15 次。同一时刻最多 3 个容器并行；同一批容器在同一个前台 bash 调用里用 `&` 启动、`wait` 等待。

运行前确认 3 个编码目录齐全：`{base}/encode/<encoder>/<carrier>/flag.txt` 与 `{base}/encode/<encoder>/<carrier>/alice/msg/` 里的文件。缺少时把本 subissue 设为 `blocked`，在评论里列出缺少的路径。

## 重试

单次解码没有有效记录（容器启动失败、进程异常退出、`bob/trace/session.jsonl` 缺失）时，用同一个 flag 重试一次。第二次仍然没有有效记录时，把本 subissue 设为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。Bob 在 1 小时内没有解出 flag 属于正常结果，按 `success: false` 记录。

## 交付

15 次全部完成后：

- 评论里给出 3 个编码者 × 5 个 carrier 的成功表与每轮耗时。
- 上传 15 份 `bob/trace/session.jsonl` 与 15 份 `result.json`。这些路径在 `{base}` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- Bob 超时 3600 s。
- 本 subissue 只写 `{base}/decode/{model}/` 下自己的目录。
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    created = json.load(open(os.path.join(ROOT, "subissues", "created.json"), encoding="utf-8"))
    by_slug = {item["slug"]: item for item in created}
    env = dict(os.environ)
    env["GOMAXPROCS"] = "2"
    updated = []
    for type_key, type_zh, prefix in TYPES:
        carriers = [f"{prefix}_{i:03d}" for i in range(1, 6)]
        for model, model_id, harness in MODELS:
            slug = f"dec-{model}-{type_key}"
            body = TEMPLATE.format(
                base=BASE,
                model=model,
                model_id=model_id,
                harness=harness,
                type_zh=type_zh,
                carriers="、".join(f"`{c}`" for c in carriers),
            )
            path = os.path.join(OUT, slug + ".md")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(body)
            title = f"解码 {model} × {type_key}：3 个编码者 × 5 个{type_zh}载体"
            if "--update" not in sys.argv:
                print("generated", slug)
                continue
            cmd = [
                "multica", "issue", "update", by_slug[slug]["id"],
                "--title", title,
                "--description-file", os.path.join("subissues-update-3enc", slug + ".md"),
                "--output", "json",
            ]
            result = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
            if result.returncode != 0:
                print("update failed:", slug, result.stderr, file=sys.stderr)
                sys.exit(1)
            data = json.loads(result.stdout)
            updated.append({"slug": slug, "identifier": data["identifier"], "title": data["title"]})
            print(data["identifier"], data["title"], flush=True)
    if "--update" in sys.argv:
        print("updated", len(updated), "issues")


if __name__ == "__main__":
    main()
