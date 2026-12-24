# Wine Radar 数据质量报告

> 生成时间：2026-12-24T01:05:45Z · 依据 latest.json 生成于 2026-12-24T01:05:01Z（7 天窗口：2026-12-17 → 2026-12-24）
> 本报告由 `python3 -m pipelines.cli radar-quality` 自动生成；条目均为采集线索（非已核验事实）。

## 检查结果

| 检查项 | 结果 | 说明 |
|---|---|---|
| URL / 标题去重 | ✅ pass | 重复组 0（URL 0 · 标题 0 · 近似标题 0） |
| 发布日期有效性 | ✅ pass | 有效 51 / 51（缺失 0 · 无法解析 0 · 未来 0 · 超窗 0） |
| 摘要完整性 | ✅ pass | 完整 51 / 51（100.0%）· 最短 126 字 · 均长 192 字 |
| 状态/分级分离 | ✅ pass | 核验状态 {'pending': 51} · 信号分级 {'S1': 51} |

**总览**：条目 51 条 · 活跃来源 5 个 · 实体标注 30 条（覆盖 58.8%）。

## 口径说明

- **去重**：canonical URL 相同、去标点/大小写/发布方后缀后的标题相同，或字符二元组/词 Jaccard 相似度 ≥ 0.72 视为近似重复；保留优先级：非发现源 > 摘要更完整 > 更早抓取。
- **日期有效性**：`published_at` 必须可解析、不晚于采集参考时间（容差 2 小时）、且不早于采集日前 7 天；缺失/未来/超窗条目会在报告中逐条列出。
- **摘要质量**：`summary_zh` 必须同时含 `【内容摘要】` 与 `【uWine 专业分析】`、长度 ≥ 60 字且不含禁用占位措辞；否则列出 item_id。
- **状态与分级**：S1–S4 表示信号等级（内容属性），`pending`/`verified`/`disputed`/`retracted` 表示核验状态（流程属性）；页面分开展示，不互相替代。
- **来源徽章**：按 `data/sources/registry.yaml` 的 `type` 映射（官方机构 / 专业媒体 / 赛事机构 / 产区机构 / 商业服务 / 发现源）。

## 清理记录

- 执行时间：2026-12-20T10:03:20Z
- 移除过期/超窗条目：201 条（逐文件计数）
- 移除日期无效条目：0 条（逐文件计数）
- 移除重复条目：1 条
- 移除的重复条目：`intel-2140e43b1f515dc4`
- 涉及文件：daily/2026-12-16.json, daily/2026-12-17.json, daily/2026-12-18.json, daily/2026-12-19.json, daily/2026-12-20.json, latest.json

## 复核命令

```bash
python3 -m pipelines.cli radar-quality            # 重新生成报告
python3 -m pipelines.cli radar-quality --fix      # 清理过期/重复条目后再生成报告
python3 -m unittest discover -s tests -p 'test_radar_quality.py' -v   # 质量门测试
```
