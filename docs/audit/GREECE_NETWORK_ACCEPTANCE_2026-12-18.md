# 验收报告：希腊产区网络集成（2026-12-18）

## 范围

补全「品种 × 产区」网络：新增 3 个希腊 PDO 产区档案 + 1 个锚定品种（Muscat Blanc à Petits Grains），并修复一个由此暴露的引擎甜度缺陷。

## 交付内容

### 1. 产区档案：`data/seed/appellations-greece.json`（新文件，3 实体）

| 实体 | 核验锚点（全部离线可查） |
|------|--------------------------|
| `appellation-samos` 萨摩斯 | Wikipedia《Samos》岛方条目："Muscat wine is made" / "Samian wine ... still produced"；MBPG 条目 Uses 节（Samos VDN/干白/Liastos、海拔 500–1000m 高品质园）；大师班 PDO Samos 1934 法规 |
| `appellation-patras` 帕特雷 | Wikipedia《Patras》城市条目："Achaia Clauss wine industry" / "most famous for its Mavrodaphne"（1861，Gustav Clauss）；MBPG 条目 "Near Patras ... Vin Doux Naturel" |
| `appellation-mantinea` 曼提尼亚 | Wikipedia《Moschofilero》："the grape required to make the 'Mantineia' PDO blanc de gris wines"；自有条目 Mantinea（Q1160195，古城遗址）作地理锚点 |

- 坐标：en.wikipedia `prop=coordinates` 声明点逐字记录（`data/raw/wikidata-greece.json`，Q156882/Q133123/Q1160195），Mantinea 注明为古城遗址点、非官方 PDO 边界中心。
- 示意多边形：复用 `add_schematic_polygons.py::ring()`（确定性种子抖动），`schematic_not_official_boundary` 标注。
- 未建档并记录原因：**Retsina**（风格保护称谓，非固定地理产区，坐标无法诚实落点——大师班内容已覆盖）；Peloponnese 容器（避免重挂 nemea/mantinea 父级、扰动既有层级）。

### 2. 锚定品种：`muscat-blanc`（小粒白麝香，入 `grapes-new.json`）

- Wikipedia《Muscat Blanc à Petits Grains》(Q1499340) 全文锚点：希腊起源、Samos/Patras 用途、Viticulture（早芽晚熟/低产/易感病）、历史（Anathelicon moschaton/Apiante、Vin de Constance）。
- **VIVC 搜索未命中**（MUSCAT BLANC A PETITS GRAINS / PETITS GRAINS / MOSCATO BIANCO 等多变体，headless 表单检索）→ 维持 Wikipedia 单源核验并在 evidence 显式披露；不虚构 VIVC 记录（assyrtiko 先例）。
- flavor 仅含条目支持的 aroma 描述；acidity/tannin/body 留空 → 引擎中性默认（medium），不编造结构。
- `typical_regions`: appellation-samos + appellation-patras + country-greece（全部有锚点）。

### 3. 网络接线

- `data.ts` REGION_SEED_FILES += `appellations-greece.json`；国家页经 parent_ids 自动列出新产区（已验证渲染）。
- `grapes-greece.json`：moschofilero → +appellation-mantinea；mavrodaphne → +appellation-patras。
- 侍酒师导出重生成：**185 候选**（46 品种 + 139 产区）。

### 4. 引擎缺陷修复：产区甜度（本轮暴露，顺带修正 7 个既有误标）

`build_appellation_profiles()` 原将 sweetness 硬编码 `"dry"`——但 styles 字段早已正确标注甜型。改为从 styles 派生（含 甜/doux/VDN/Liastos/straw 标记 → `sweet`，否则 `dry`）。修正名单：samos、patras（新）+ **montilla-moriles、porto、setubal、neusiedlersee、rutherglen、niagara-on-the-lake、moscato-dasti**（既有，逐一核实均为真甜型产区）。甜点配酒逻辑（`foodKey === 'dessert' && sweetness === 'dry'` 冲突规则）随之正确。葡萄级 sweetness 维持 `"dry"` 默认——引擎注释明示「不在数据之外发明甜度」，甜度属产区/风格语境。

### 5. 测试（+13：295 总通过）

- `tests/test_greece_network.py`（10 例）：实体形状/父级/地图数据、签名葡萄全部可在种子中解析、核验证据离线字符串断言、加载器注册、品种→产区接线、muscat-blanc 披露约束（无 VIVC 键）、导出集成。
- `tests/test_sommelier_export.py`（+3）：甜型产区标记 sweet（7 例抽查）、干型保持 dry、葡萄级 dry 默认不变。

## 验证结果（全部现跑）

| 项 | 结果 |
|----|------|
| `python3 -m unittest discover -s tests` | **295 通过，0 失败** |
| `npx astro check` | 0 errors / 0 warnings |
| `npm test`（首页 picks 接缝） | 10/10 |
| `SITE_BASE=/uWine npm run build` | **687 页**（+4：3 产区 + 1 品种） |
| `python3 scripts/check_links.py apps/site/dist` | **27,267 链接，0 断链** |
| `python3 -m pipelines.cli validate` | OK |
| 渲染抽查 | country-greece 列出全部新产区；samos/patras/mantinea 页含 VDN/Achaia Clauss/blanc de gris 锚点内容 |

## 边界与未做

- 土壤字段多处「待核」——岛方/城市条目未列明土壤类型，不编造。
- Mantinea 坐标为古城遗址声明点（已披露）；官方 PDO 边界需希腊 OPE 名录 GIS 源（后续）。
- muscat-blanc 的 VIVC 缺失未填补；若未来以异名命中可升级双源。
- MBPG 历史/ trivia 素材（Vin de Constance、查理曼时期 Frontignan 出口）未入档案——留作 deep-fields 后续轮。

## 提交

- feat: Greek appellation network — Samos/Patras/Mantineia PDO profiles + Muscat Blanc anchor grape + sweetness derivation fix