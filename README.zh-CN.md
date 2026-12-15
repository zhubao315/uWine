# uWine 葡萄酒知识与产业情报平台

**Wine Intelligence. Knowledge. Community. Business.**

> 让好酒被看见，让懂酒的人获利。

uWine 是一个开放式葡萄酒智能平台：以专业知识为基础，以持续情报监测为引擎，以结构化数据为底座，帮助爱好者、商家与酒庄作出更好的决策。

- 产品：[docs/product/PRD.md](docs/product/PRD.md) · 架构：[docs/architecture/overview.md](docs/architecture/overview.md)
- 方法论：[docs/methodology/12-variables.md](docs/methodology/12-variables.md)
- 版本 **v0.0.1**：[CHANGELOG.md](CHANGELOG.md) · [ROADMAP.md](ROADMAP.md)

---

## v0.0.1 的范围

本版本是 V2.0 战略中的 **P0 产品地基 + P1 公开首发**切片。

| 已交付 | 明确未交付 |
|---|---|
| 仓库与治理文档 | 用户账号 / 私人酒窖云同步 |
| Astro 站点：6 个核心页 + Docs + About + 404 | 实时 AI 对话后端 |
| 12 变量框架数据（源自作者统一规范） | 商家库存 SaaS |
| JSON Schema：实体、来源、证据、信号、价格观察 | 在线酒类交易 / 佣金 |
| Source Registry：权威等级与许可字段 | 复杂会员计费 |
| 标准库 Python 管线：采集→清洗→实体识别→核验→信号→周报 | 大规模酒款自动爬取 |
| 幂等运行时：书签、重试、告警、二次完整性检查 | 社交关系 / 私信 |
| Schema 与管线测试 | — |

**所有样例均标注为样例。** 不把虚构的奖项、评分、价格或商业主张当作事实呈现。

---

## 目录

```
apps/site/          站点（Astro + TS + Tailwind + React Islands + MapLibre）
schemas/            JSON Schema 2020-12 契约
data/               来源登记、种子、12变量、样例、原始样本
pipelines/          标准库 Python 情报管线与 CLI
integrations/ulife/ 私有知识导出契约（不含任何 vault 原文）
docs/               产品、架构、治理、方法论、Radar、开发
tests/              Schema 与管线测试
.github/workflows/  ci / pages / radar-collect / link-check
```

## 快速开始

```bash
cd apps/site && npm install && npm run dev
# 构建：SITE_BASE=/<repo-name> npm run build
```

```bash
python3 -m pipelines.cli validate
python3 -m pipelines.cli run --dry-run
python3 -m pipelines.cli report
python3 -m unittest discover -s tests -v
```

不需要任何 API Key、Token 或私有知识库文件。

---

## 五条设计原则

1. **一个事实，三个视角**——爱好者、商家、酒庄各得行动建议，不是三个不同的"真相"。
2. **证据先于洞见**——`Source → Evidence → Event → Signal`；LLM 只解释，不编造。
3. **可比性先于价格判断**——酒款、年份、规格、币种、税费、渠道、市场、采集日期必须匹配。
4. **信号分级**——S1 信息 / S2 趋势 / S3 异常 / S4 机会；S3/S4 有明确质量门槛。
5. **公共知识与商业服务分离**——付费不改变客观评价与信号可信度。

> **命名提醒**：uWine 目前为项目工作名。正式发布品牌前需完成中国、欧盟、美国商标与域名检索（第 9、35、41、42 类，涉及酒类交易再加第 33 类）。
