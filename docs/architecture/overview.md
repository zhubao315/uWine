# 架构总览（v0.0.1）

```
                    ┌─────────────────────────── GitHub Pages (static) ───────────────────────────┐
                    │  apps/site  (Astro + TS + Tailwind + React Islands + MapLibre)              │
                    │  /  /radar/  /atlas/  /knowledge/  /framework/  /business/  /docs/  /about/ │
                    └───────▲───────────────────────────────────────────────────▲──────────────────┘
                            │ build-time JSON                │ deploy (pages.yml)
        ┌───────────────────┴──────────────────┐   ┌─────────┴──────────────────┐
        │ data/  (single source of truth)      │   │ GitHub Actions           │
        │  sources/registry.yaml               │   │  ci · pages · radar      │
        │  curated/variables.json (12 vars)    │   │  link-check              │
        │  seed/regions.json · examples/       │   └──────────────────────────┘
        │  raw/ · candidates/                  │
        └───────▲──────────────────────────────┘
                │ export contract (reviewed, sanitised)
        ┌───────┴──────────────────────────────┐
        │ uLife private vault (NOT in repo)    │
        │  《一杯酒的变量》  agent runtime     │
        └──────────────────────────────────────┘

        pipelines/ (Python stdlib + PyYAML/jsonschema for validation only)
        raw → normalize → entity-resolve → evidence → verify → signal rules
            → candidate queue → human review → publish → weekly report
        runtime: bookmark · retry · alert · receipt-before-state · 2nd integrity check
```

## 模块职责

| 模块 | 职责 | 关键约束 |
|---|---|---|
| `apps/site` | 公开展示与交互演示 | 数据只读自 `data/`；无密钥；未实现功能标为规划态 |
| `schemas/` | JSON Schema 2020-12 契约 | 实体、Source、Evidence、Signal、PriceObservation；S4 需 ≥2 条已核验证据 |
| `data/` | 唯一数据源 | 样例一律 `*_example` + `pending`；每条带来源与核验状态 |
| `pipelines/` | 情报处理管线 | LLM 只解释不造事实；规则定级；失败不推进书签 |
| `integrations/ulife/` | 私有知识导出契约 | 不提交 vault 原文、路径、密钥、运行时代码 |

## 技术选型与理由

Astro（内容型静态站 + SEO）· Tailwind 3（设计系统）· React Islands（地图/变量浏览器等局部交互）
· MapLibre GL（产区地图）· Python 标准库管线（可移植）· JSON/YAML（早期开源与版本管理）
· GitHub Actions（CI/批处理）。未来后端 FastAPI + PostgreSQL + pgvector；
第一阶段不引入 Neo4j/Redis/消息队列/微服务。

## 自动化发布链路

CI（校验/测试/构建/链接检查）→ Pages（主干合并后部署）→ Radar（定时采集只生成候选与待审 PR，
不自动直发首页）。注意：`GITHUB_TOKEN` 推送不触发 Pages 构建，需显式链路；
定时工作流可能延迟，仓库 60 天无活动会被停用。
