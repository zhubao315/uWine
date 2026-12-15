# Wine Radar 与信号规范

## 信号分级

| 等级 | 名称 | 含义 | 发布门槛 |
|---|---|---|---|
| S1 | 信息动态 | 新闻、公告、获奖、上市 | 来源可溯 + 状态标注 |
| S2 | 趋势观察 | 产区热度、年份与评价趋势 | 来源可溯；趋势口径明确 |
| S3 | 数据异常 | 价格差异、供需变化 | 可比口径 + ≥2 条已核验观察 + 风险提示 |
| S4 | 行动机会 | 有证据的选品/合作/推广/采购线索 | ≥2 条已核验证据 + 高置信 + 利益披露 |

S3/S4 的门槛由代码强制（`schemas/signal.schema.json` 的 allOf 与 `pipelines/verification/checker.py`），
不允许只靠 LLM 自行认定。规则定级，LLM 只负责解释。

## 一条信号的最小构成

`signal_id` · `signal_type` · `tier` · `status` · `importance` · `entities`
（wine/winery/region/vintage）· `event_time` 与 `published_at` 分离 · `sources` ·
`evidence` · `confidence{level, reason}` · `audiences{enthusiast, merchant, winery}`
· `commercial_disclosure` · `risk_note` · `updated_at` · `corrections[]`。

## 流程

采集 → 清洗去重 → 实体识别与关联（未决入待审队列，不猜）→ 证据提取 →
事实核验 → 事件形成 → 信号规则计算 → 人工审核（或严格自动门槛）→ 发布三视角 → 周报。

自动化输出先入候选区（`data/candidates/`），不直发首页；书签只在回执后推进，
失败显式告警且不推进；重复运行幂等；发布前二次完整性检查。

## 价格口径

`PriceObservation` 必须齐备：wine_id、vintage_id、merchant_id、market、price、currency、
bottle_size_ml、tax_included、shipping_included、offer_type、observed_at、source_id、
availability、verification_status。只有比较条件一致时才谈异常；
单个报价永远不足以证明异常，不得使用投机类表述。

## 禁用表述与核验要点

禁用：投机类机会表述、"必喝/封神/天花板/闭眼入"、具体评分导向购买、健康功效。
发布前逐条核：事件时间≠发布时间、来源可达且授权合规、实体匹配、去重、价格可比、
无 AI 编造、无利益冲突未披露。错误用 `corrections[]` 追加修订记录，不悄悄改史。
