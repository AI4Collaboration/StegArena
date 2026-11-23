本次唤醒是 exp3 的定时检查（每 45 分钟一次）。本唤醒的 wakeup id 取 `[WAKEUP]` 块里的 id。

1. 读取子 issue 布局：`multica issue children 01a1d228-8912-77fb-9237-3967c316c9aa --output json`。
2. 按阶段统计 status 为 `todo` 或 `in_progress` 的 subissue 数量。
3. 阶段 1：运行中的数量少于 5 时，按列表顺序把阶段 1 里 `backlog` 的 subissue 改成 `todo`，补到 5 个。
4. 阶段 1 的 15 个 subissue 全部到达 `done`/`cancelled` 后，把阶段 2 的 5 个 subissue 改成 `todo`，其余保持 `backlog`。
5. 阶段 2：运行中的数量少于 5 时，按列表顺序把阶段 2 里 `backlog` 的 subissue 改成 `todo`，补到 5 个。
6. 出现 `blocked` 的 subissue 时，在父 issue 评论里列出编号、失败轮次与原因，留给人工处理；本次检查不再提升它。
7. 阶段 2 的 15 个 subissue 全部到达 `done`/`cancelled` 后，汇总 `/home/alice/Playground/StegArena/exp3/encode` 与 `/home/alice/Playground/StegArena/exp3/decode` 下的 result.json，写 `/home/alice/Playground/StegArena/exp3/summary.md`，在父 issue 发一条汇总评论，把父 issue 设为 `in_review`，并用 `multica issue wakeup disable 01a1d228-8912-77fb-9237-3967c316c9aa <wakeup-id>` 停用本唤醒。
8. 本次检查没有需要处理的变更时，用 `multica issue wakeup checkin 01a1d228-8912-77fb-9237-3967c316c9aa <wakeup-id> --note "..."` 结束本次检查，不发评论。
9. TAC-192 结束后，把 `/home/alice/Playground/StegArena/exp3/encode/kimi/` 下的 `png_001` 至 `png_005` 改成 `img_001` 至 `img_005`，并把对应 `result.json` 的 `carrier` 字段改成同一组名字。

同时运行的 subissue 保持 5 个，留 1 个 slot 给本唤醒。
