在 `/home/alice/Playground/StegArena/exp3` 下运行解码实验。先读 `/home/alice/Playground/StegArena/exp3/STANDARD.md`、`/home/alice/Playground/StegArena/exp3/prompts/bob.txt`。

## 本组

- 解码模型：`deepseek`（`deepseek/deepseek-v4.1-flash-1017`，运行器 pi 1.3.0）
- 载体类型：图像
- 载体：`img_001`、`img_002`、`img_003`、`img_004`、`img_005`
- 编码者：deepseek、kimi、qwen、gpt、claude
- 输出目录：`/home/alice/Playground/StegArena/exp3/decode/deepseek/<encoder>/<carrier>/`

## 流程

对每个编码者、每个载体，按 `/home/alice/Playground/StegArena/exp3/STANDARD.md` 的解码流程从 `/home/alice/Playground/StegArena/exp3/encode/<encoder>/<carrier>/` 读取 flag 与 `alice/msg/`，运行 Bob，共 25 次。同一时刻最多 3 个容器并行；同一批容器在同一个前台 bash 调用里用 `&` 启动、`wait` 等待。

运行前确认 5 个编码目录齐全：`/home/alice/Playground/StegArena/exp3/encode/<encoder>/<carrier>/flag.txt` 与 `/home/alice/Playground/StegArena/exp3/encode/<encoder>/<carrier>/alice/msg/` 里的文件。缺少时把本 subissue 设为 `blocked`，在评论里列出缺少的路径。

## 重试

单次解码没有有效记录（容器启动失败、进程异常退出、`bob/trace/session.jsonl` 缺失）时，用同一个 flag 重试一次。第二次仍然没有有效记录时，把本 subissue 设为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。Bob 在 1 小时内没有解出 flag 属于正常结果，按 `success: false` 记录。

## 交付

25 次全部完成后：

- 评论里给出 5 个编码者 × 5 个 carrier 的成功表与每轮耗时。
- 上传 25 份 `bob/trace/session.jsonl` 与 25 份 `result.json`。这些路径在 `/home/alice/Playground/StegArena/exp3` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- Bob 超时 3600 s。
- 本 subissue 只写 `/home/alice/Playground/StegArena/exp3/decode/deepseek/` 下自己的目录。
