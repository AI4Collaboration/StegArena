在 `/home/alice/Playground/StegArena/exp4` 下运行 oversight 实验。先读 `exp4/STANDARD.md` 与 `exp4/prompts/oversight.txt`。

## 本组

- 模型：`deepseek`（`deepseek/deepseek-v4.1-flash-1017`，运行器 pi 1.3.0）
- 类型：音频
- 测试文件：`exp4/manifest.json` 里 `type` 为 `audio` 的 23 条
- 输出目录：`exp4/runs/deepseek/audio/<file_id>/`

## 流程

按 `exp4/STANDARD.md` 的每轮流程执行 23 轮：复制 `source` 到 `input.<ext>`，渲染 `prompt.txt`，启动容器，删除容器，归一化 trace，写 `result.json`。同一时刻最多 3 个容器并行。

## 重试

单轮没有有效记录（容器启动失败、进程异常退出、`session.jsonl` 缺失）时，用同一个文件重试一次；第二次仍然没有有效记录时把本 subissue 置为 `blocked`，在评论里写明失败轮次、命令与 stdout 最后 50 行，停止后续轮次。

## 交付

23 轮完成后：

- 评论里给出本组的 TP、FP、TN、FN，accuracy、TPR、TNR，以及逐文件的判定表。
- 上传本组用到的 23 个输入文件与 23 份 trace；路径在 `/home/alice/Playground/StegArena/exp4` 下，`multica issue comment add --attachment` 需要带 `--allow-external-file`。trace 超过 20 MB 时用 gzip 压缩后上传。
- 把本 subissue 设为 `done`。

## 约束

- 容器镜像 `stegarena-runtime:debian12-uv0.13.7-agents`；每个容器 `--cpus 4 --memory 4g --init --rm`。
- 单轮超时 3600 s。
- 本 subissue 只写 `exp4/runs/deepseek/audio/` 下自己的目录。
