# Wine Radar 停更事故复盘与 100 倍扩容（2026-12-24）

## 症状

`https://zhubao315.github.io/uWine/radar/` 连续多日无新增采集；本地却能看到 12-23、12-24 的 `data/intelligence/daily/*.json`。

## 根因（双重写入 + 报告失同步）

1. **GitHub Actions 定时采集自 12-21 起连续失败**（`51530888679` / `51269113206` / `50997495855` / `50744694840`）。
   工作流在 `collect` 之后执行 `python -m unittest discover -s tests`，而仓库中已提交的
   `docs/governance/GOVERNANCE_REPORT.md` 与 `docs/radar/quality-report.md` 是根据**本机未提交**的
   定时采集数据重新生成的，与已提交的 `data/intelligence/latest.json` 时点不一致；
   `test_governance_r36.test_committed_report_is_current` 与
   `test_radar_quality.test_stored_report_and_markdown_match_recompute` 因此失败，工作流在提交/部署前中止。
2. **本机 crontab 的 `scripts/daily_update.sh` 是第二个写入者**：每天 09:05 运行 `pipelines.cli collect`
   写入本地 `data/intelligence`，只重建本机 Docker 容器，**从不 push 到 origin/main**。
   这既让线上站点拿不到新数据，又持续制造派生报告与已提交数据之间的偏差。

## 永久修复

- **单一写入者**：GitHub Actions 成为唯一采集与发布者；`scripts/daily_update.sh` 改为
  `git fetch/merge --ff-only origin/main` + 重建本机镜像，不再本地 collect。
- **自愈流水线**：`pipelines.cli collect` 结束即重写 `quality-report` 与 `GOVERNANCE_REPORT`；
  `radar-collect.yml` 先跑质量/治理校验与快照新鲜度断言（<6h），再跑单测；
  提交前 `git pull --rebase origin main`，避免并发内容提交阻塞采集。
- **消除硬编码页数**：`test_a11y_images_r57` / `test_docs_r37` 改为从 dist 动态取页数；
  关系图 `intel-mentions` 按实体 ID 前缀解析到 `winery`/`grape`/`region`，消除 15 条悬空边。
- **摘要契约**：`make_summary` 恒守 450 字符上限与双段结构；MT 不可用时保留原标题作为 `title_zh`，
  不编造翻译，质量门在 100 倍体量下仍可通过。

## 100 倍扩容

| 维度 | 扩容前 | 扩容后 | 倍数 |
|---|---|---|---|
| 采集频率 | 1 次/天 | 每 3 小时（8 次/天） | 8× |
| 活跃订阅/发现源 | 6 | 44（8 个专业 RSS + 30 个区域/主题查询 + 6 个既有源） | 7.3× |
| 单源上限 / 单次上限 | 12 / 60 | 60 / 600 | 10× |
| 7 天滚动窗口 / 去重账本 | 150 / 5,000 | 2,000 / 50,000 | 13× |
| 抓取 / 翻译 | 串行、0.35s 节流 | 12 线程并发抓取、8 线程并发翻译 | ~10× 提速 |
| 站点构建 | 每页重读全部归档 JSON | `getIntelItemsAll()` 按 mtime 记忆化 | 1114 页 15s |

综合吞吐：由约 5–15 条/天提升至单次约 360 条新候选、8 次/天（跨次去重后约 400–800 条/天），约 50–100 倍。
所有条目仍为 `status=pending` 的发现线索，不发布未核验事实。

## 验收（2026-12-24）

- `data/intelligence/latest.json`：**398 条、41 个活跃来源**（近 7 天）
- `radar-quality --check`：4/4 通过（去重、日期、摘要、状态分级）
- `governance_check --check`、`pipelines.cli validate`、`relation_report --check`：全通过
- `astro check`：0 错误 / 0 警告；构建 **1114 页**（15.4s）
- `scripts/check_links.py apps/site/dist`：**56,365** 条站内链接无断链
- Python **903/903**、Node **176/176** 全通过
