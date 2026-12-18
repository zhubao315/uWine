# Radar 首页新鲜度接缝：契约与回归测试（2026-12-18）

## 背景

上一轮核查发现：`/radar/` 采集正常运行（12-18 有当日条目），但首页 picks 未展示这些条目。根因不是采集故障，而是 `getHomePicks()` 的**评分与栏目截断**：低权重源（google-news 0.6/0.4）在候选竞争中被高权重源挤出，属设计行为（来源权威性优先）。同时确认了一个必须长期守住的语义：**采集日期（captured_at）≠ 发布日期（published_at）**——重新爬到的旧文章不能因为"今天被采到"就读作今日新闻。

该逻辑此前没有任何测试覆盖；本轮在真实接缝处补上回归测试。

## 接缝契约（现由测试钉死）

被测对象：`apps/site/src/lib/data.ts` 的 `getHomePicks()` —— `index.astro` 实际调用的同一函数（非复制品）。

| # | 契约 | 测试 |
|---|------|------|
| 1 | `published_at` 优先于 `captured_at`：发布 45 个月、当日采集的旧文**不得**出现在首页 | fixture：rediscovered old article |
| 2 | 发布新、采集旧的条目保留（发布日期驱动评分） | fixture |
| 3 | 无 `published_at` 时回退 `captured_at`；两者皆无则保留（档案页负责呈现年龄） | fixture ×2 |
| 4 | 30 天截止**含边界**：整 30 天保留，31 天剔除 | fixture |
| 5 | 同权重候选按新鲜度分层排序：≤2d > ≤7d > 更老 | fixture |
| 6 | 多视角条目只进一个栏目（winery > merchant > enthusiast），不跨栏重复 | fixture + 活体数据 |
| 7 | 降级类目（葡萄酒旅游、纯烈酒）即使新鲜高分也不上首页 | fixture |
| 8 | 活体不变量：真实 feed 的每个 pick 都「新鲜或无日期」，且无降级关键词；无未来日期（>1d 时钟偏移即失败） | live-feed invariant ×2 |

## 实现方式

- **可注入重构**（行为中性）：`getHomePicks(perPerspective, opts?)` 新增可选 `{ now?, items? }`——测试注入固定时钟与夹具条目；生产路径（`index.astro` 无参调用）完全不变。
- **测试运行器**：Node 24 原生 TS 类型剥离 + `node:test`，直接 import 真实 `data.ts`（零新依赖）。位置 `apps/site/tests/home-picks.test.ts`，命令 `npm test`（`node --test "tests/*.test.ts"`）。
- **CI 接线**：`.github/workflows/ci.yml` site job 新增 "Unit tests" 步骤；Node 版本 22 → 24（与本地验证环境一致，Astro 5 兼容）。

## 验证

- `npm test`：10/10 通过（8 fixture + 2 活体不变量）
- `npx astro check`：0 errors
- Python 测试、构建、链接检查、pipeline validate：见本轮提交信息

## 边界与未做

- **不改动**评分权重与栏目分配算法——本轮只钉契约，不调策略。低权重源条目被挤出是设计行为；若未来要调整（如保证新条目最低曝光），属产品决策，另起一轮。
- `getHomePicks` 中的 backfill 循环与主循环谓词相同，实际为死代码（主循环已穷尽同谓词候选）。未删除（超出本轮范围），记录在案。
- 未来日期条目目前会被当作"最新"（ageDays 钳为 0）且永不过期的过滤语义——活体不变量测试以 >1d 偏移告警兜底；是否加硬性未来日期过滤属策略变更，未动。