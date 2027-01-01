# uWine 跨模块关系报告

> 由 `pipelines/relation_report.py` 从既有种子与情报数据确定性生成，不含网络请求、不含人工推荐。
> 关系只统计数据中明确存在的引用；正文相似度推断不计入。悬空引用与孤儿节点如实列出，不做静默丢弃。

## 1. 节点与边

| 类型 | 节点数 |
|---|---:|
| 品种 `grape` | 108 |
| 产区 `region` | 280 |
| 酒庄 `winery` | 121 |
| 知识 `article` | 24 |
| 变量 `variable` | 12 |
| 资料库 `library` | 16 |
| 情报 `intel` | 1597 |
| 模块 `module` | 2 |

| 关系 | 边数 |
|---|---:|
| 知识 → 相关实体 `article-related` | 100 |
| 品种 → 典型产区 `grape-typical-region` | 226 |
| 情报 → 匹配实体 `intel-mentions` | 1053 |
| 酒庄 → 母产区 `winery-located-in` | 121 |
| **合计（去重）** | **1500** |

## 2. 五模块交叉矩阵（无向互惠计数）

| | 品种 | 产区 | 酒庄 | 知识 | 情报 |
|---|---:|---:|---:|---:|---:|
| 品种 | — | 226 | 0 | 0 | 0 |
| 产区 | 226 | — | 121 | 0 | 1032 |
| 酒庄 | 0 | 121 | — | 0 | 21 |
| 知识 | 0 | 0 | 0 | — | 0 |
| 情报 | 0 | 1032 | 21 | 0 | — |

## 3. 覆盖与孤儿

| 指标 | 已连接 | 总数 |
|---|---:|---:|
| `grape_with_region` | 108 | 108 |
| `region_with_grape` | 148 | 280 |
| `region_with_winery` | 44 | 280 |
| `region_with_intel` | 82 | 280 |
| `intel_with_region` | 886 | 1597 |

| 模块 | 孤儿节点（无任何入/出边） |
|---|---:|
| 品种 `grape` | 0 |
| 产区 `region` | 89 |
| 酒庄 `winery` | 0 |
| 知识 `article` | 0 |
| 情报 `intel` | 701 |

有孤儿的模块（最多列 10 个）：

- 产区：appellation-aconcagua-costa、appellation-alexander-valley、appellation-altamira、appellation-alto-maipo、appellation-anjou、appellation-apalta、appellation-awatere-valley、appellation-calatayud、appellation-campo-de-borja、appellation-carneros …
- 情报：intel-000354b939241f3e、intel-001385e476ae9f0d、intel-006b3b50475518fa、intel-0070e49ce5565379、intel-00e4522d201a1edb、intel-014120b22ca0544d、intel-01464a2771096605、intel-016a7bf963780729、intel-01fc525ac904c9f9、intel-026fea3d71ec58b5 …

## 4. 悬空引用

无：所有引用的目标都能在节点表中找到。

## 5. 枢纽节点（度数 Top 10）

| 类型 | 节点 | 度数 |
|---|---|---:|
| 产区 | `region-champagne` | 143 |
| 产区 | `country-italy` | 103 |
| 产区 | `region-napa-valley` | 93 |
| 产区 | `country-us` | 79 |
| 产区 | `country-france` | 72 |
| 产区 | `country-china` | 64 |
| 产区 | `country-spain` | 38 |
| 产区 | `country-uk` | 38 |
| 产区 | `region-ningxia-helan` | 36 |
| 产区 | `region-california` | 35 |

## 6. 口径与已知缺口

- 情报实体引用：1053 / 1053 可解析到已知节点（产区/国家/酒庄/品种），未解析 0 条（见第 4 节）。
- 知识文章的 related_entities 目标类型分布：{"article": 75, "module": 1, "variable": 24}。当前知识内容以方法论为主，尚无品种/产区/酒庄的策展引用；关系页只在数据存在时显示。
- 品种↔产区、酒庄↔产区为同一对数据的双向渲染，互惠对数分别为 226 与 121。
- 不含：正文提及自动匹配、价格/评分/奖项关系、用户行为数据。
