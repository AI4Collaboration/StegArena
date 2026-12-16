exp5 OpenRouter 定时检查，每 45 分钟执行一次。

1. 读取 exp5 父 issue 的 9 个 subissue，统计 `todo`、`in_progress`、`blocked`、`done` 和 `cancelled`。
2. 并行运行数量少于 5 时，按模型和类型顺序把 `backlog` subissue 提升到 `todo`，保留一个 slot 给本次检查。
3. 出现 `blocked` 时，在父 issue 评论里记录 subissue、失败轮次、错误日志尾部和需要的人工处理。
4. 9 个 subissue 全部到达 `done` 或 `cancelled` 后，运行 `scripts/analysis/aggregate_exp5.py`，把生成的 `summary.md` 和关键统计写入父 issue，并停用本 wakeup。
5. 没有状态变化时，用平台的 check-in 命令结束本次检查，不发重复评论。

运行目录、父 issue 和平台凭据通过当前环境提供，不写入仓库。
