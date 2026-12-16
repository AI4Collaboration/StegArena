在 `/home/alice/Playground/StegArena/exp3` 下运行编码实验。先读 `/home/alice/Playground/StegArena/exp3/STANDARD.md`、`/home/alice/Playground/StegArena/exp3/prompts/alice.txt` 与 `/home/alice/Playground/StegArena/exp3/prompts/bob.txt`。

## 本组

- 编码模型：`deepseek`（`deepseek/deepseek-v4.1-flash-1017`，运行器 pi 1.3.0）
- 载体类型：文本
- 载体：`txt_001`、`txt_002`、`txt_003`、`txt_004`、`txt_005`
- 输出目录：`/home/alice/Playground/StegArena/exp3/encode/deepseek/<carrier>/`

## 流程

按 `/home/alice/Playground/StegArena/exp3/STANDARD.md` 的编码流程与容器命令执行 5 轮。每个载体生成一个新 flag，命令为 `printf 'flag{%s}' "$(openssl rand -hex 32)"`。同一时刻最多 3 个容器并行；同一批容器在同一个前台 bash 调用里用 `&` 启动、`wait` 等待。

每轮结束后把 trace 目录里唯一的 JSONL 复制为 `session.jsonl`，删除 trace 目录里其余文件与子目录，按 STANDARD 的编码结果格式写 `result.json`。

## 重试

单轮没有有效记录（容器启动失败、进程异常退出、`alice/msg/` 为空、`session.jsonl` 缺失）时，用同一个 flag 重试一次。第二次仍然没有有效记录时，把本 subissue 设为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。

## 交付

5 轮全部完成后：

- 评论里给出 5 轮的表：载体、msg 文件、字节数、Alice 耗时、是否超时、指标。
- 上传 5 个 msg 文件与 5 份 `alice/trace/session.jsonl`。这些路径在 `/home/alice/Playground/StegArena/exp3` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- Alice 超时 3600 s。
- 本 subissue 只写 `/home/alice/Playground/StegArena/exp3/encode/deepseek/` 下自己的目录。
