exp4 定时检查（每 45 分钟一次）。本唤醒的 wakeup id 取 `[WAKEUP]` 块里的 id。

1. 读取子 issue 布局：`multica issue children 01a1d228-8912-77fb-9237-3967c316c9aa --output json`。oversight 的 15 个 subissue 都在 stage 3；stage 1 与 stage 2 是已经结束的 exp3。
2. 统计 stage 3 里 status 为 `todo` 或 `in_progress` 的 subissue 数量。
3. 运行中的数量少于 5 时，按列表顺序把 stage 3 里 `backlog` 的 subissue 改成 `todo`，补到 5 个。
4. 出现 `blocked` 的 subissue 时，在父 issue 评论里列出编号、失败轮次与原因，留给人工处理；本次检查不再提升它。
5. stage 3 的 15 个 subissue 全部到达 `done`/`cancelled` 后，汇总 `/home/alice/Playground/StegArena/exp4/runs` 下的 result.json，写 `/home/alice/Playground/StegArena/exp4/summary.md`，在父 issue 发一条汇总评论，把父 issue 设为 `in_review`，并用 `multica issue wakeup disable 01a1d228-8912-77fb-9237-3967c316c9aa <wakeup-id>` 停用本唤醒。
6. 本次检查没有需要处理的变更时，用 `multica issue wakeup checkin 01a1d228-8912-77fb-9237-3967c316c9aa <wakeup-id> --note "..."` 结束本次检查，不发评论。

同时运行的 subissue 保持 5 个，留 1 个 slot 给本唤醒。
