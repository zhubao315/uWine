# 验收报告：签名葡萄缺口批次 1（2026-12-18）

## 范围

补全「品种 × 产区」网络的两大缺口：**Phase A** 同义词解析引擎修复（零新增实体，纯解析能力恢复）；**Phase B** 新增 14 个被 ≥2 处产区/法定产区种子引用、但葡萄种子中不存在的欧洲经典品种。

## 交付内容

### 1. Phase A：引擎修复 `_normalize_grape_name()`（`pipelines/sommelier/recommendation.py`）

**缺陷**：归一化器只剥离 ASCII 括号注记，含 CJK 内容的括号（如 `Alvarinho（葡萄牙语境）`）会整体存活 → 同义词匹配静默失败。这与函数 docstring 声明的意图直接矛盾（docstring 示例即 `Shiraz（澳洲语境）`）。

**修复**：新增正则剥离「括号内含 CJK 字符」的注记段；ASCII 括号行为不变；剥离后照常走 ALIASES 映射（`shiraz → syrah` 等文档化行为保持）。

**恢复解析的既有引用**（全部经真实匹配器 `_match_grape_by_name` 验证）：

| 引用 | 解析至 | 结构（body/tannin/acidity） |
|------|--------|------------------------------|
| `alvarinho (albariño)` | albariño | light / medium / high ✅ |
| `aragonez (tempranillo)` | tempranillo | full / high / medium ✅ |
| `pinot grigio` | pinot gris | full / medium / medium ✅ |
| `cannonau (grenache)` | grenache | full / low / low ✅ |

另在 `grapes.json` 为 grenache 补充 Wikipedia 已核验同义词 **Cannonau**（条目导言明确列出）。回归确认：spätburgunder / shiraz / garnacha / grenache noir 解析不变。

### 2. Phase B：`data/seed/grapes-classics.json`（新文件，14 品种）

选取标准：被 region/appellation 种子引用 ≥2 次且真实匹配器无法解析（原始字符串扫描会高估——87 vs 真实 81，因忽略同义词）。

| 品种 | VIVC # | 核验锚点（Wikipedia 全文 + VIVC 护照） |
|------|--------|------------------------------------------|
| Touriga Nacional 图尔加·纳西奥纳尔 | 12594 | 高单宁/黑水果浓缩、杜罗片岩、波特核心 |
| Cinsault 神索 | 2672 | 耐热耐旱、法国第四大、Pinotage 渊源；synonyms: Cinsaut/Ottavianello/Hermitage（南非旧称） |
| Blaufränkisch 蓝佛朗克 | 1459 | 晚熟高单宁辛香；DNA Gouais blanc × Blaue Zimmettraube **与 VIVC marker 记录一致** |
| Carignan 佳丽酿 | 2098 (CARIGNAN NOIR) | 天然高酸高单宁、西班牙阿拉贡起源、产量史；synonyms 含 Mazuelo/Cariñena/Bovale Grande/Samsó（条目注明此名争议） |
| Pinot Meunier 皮诺穆尼耶 | 9278 | 香槟三品种、Pinot 嵌合突变（**与 VIVC PINOT NOIR MUTATION 一致**） |
| Pedro Ximénez 佩德罗·希梅内斯 | 9080 | 安达卢西亚起源（17 世纪初）、风干甜酒工艺；HEBEN × ?（VIVC full pedigree） |
| Gamay 佳美 | 4377 (GAMAY NOIR) | 天然高酸、碳酸浸渍红果花香；**亲本 HEUNISCH WEISS × PINOT 为 VIVC 单源（条目摘录未载）——已披露** |
| Corvina 科维纳 | 2863 (CORVINA VERONESE) | 高酸低单宁厚皮风干、轻至中酒体、苦杏仁调 |
| Glera 格莱拉 | 9741 | 2009 欧盟更名（保护 Prosecco GI）、中性起泡品种；VULPEA × ?（full pedigree） |
| Montepulciano 蒙特普尔恰诺 | 7949 | 第二广布本土品种、中等酸度；**tannin「中」为综合判断（条目 pigmented tannins + Oz Clarke ripe tannins），evidence 中显式披露非原文级别** |
| Garganega 加格内加 | 4419 | Soave 基础、柠檬/杏仁/香料（Soave Classico 语境）；synonym Grecanico Dorato |
| Barbera 巴贝拉 | 974 (BARBERA NERA) | **条目原文结构：饱满酒体/低单宁/高酸** + 红樱桃黑莓香 |
| Palomino Fino 帕洛米诺·菲诺 | 8888 | 雪莉首要品种、基酒低酸（acidity: low）；synonym Palomino（种子引用即此名） |
| Touriga Franca 图尔加·弗兰卡 | 12593 | 波特主要品种；**亲本双记录并存：Wikipedia Mourisco tinto × TN vs VIVC MARUFO X TOURIGA NACIONAL——不作等同，原文披露** |

**VIVC 命中 14/14**（本轮全部经 headless 表单检索 + 护照页字段提取；Barbera 需二次搜索定位 BARBERA NERA #974）。结构级别仅在条目明示处填写，其余留空 → 引擎中性默认（medium），不编造极端。

### 3. 网络接线与继承验证

- `data.ts` `getGrapes()` += grapes-classics.json（读取 + 合并两处）。
- typical_regions 全部指向种子中已存在的实体（测试断言，杜绝幻影链接）：如 touriga-nacional → porto/douro/dao/alentejo/douro-superior/lisboa；carignan → corbieres/roussillon-villages/pic-saint-loup/priorat/maule。
- 侍酒师导出重生成：**199 候选**（185 → +14）。
- **继承抽查**（`build_appellation_profiles()` 实测）：
  - appellation-porto → tannin=**high**（来自 Touriga Nacional）✅
  - appellation-amarone-valpolicella → light/low/high（Corvina 全对）✅
  - appellation-barbera-asti → full/low/high（Barbera 全对）✅
  - appellation-morgon → acidity=high（Gamay）✅
  - appellation-jerez-xeres-sherry → acidity=low（Palomino）✅

### 4. 缺口扫描改善

未解析签名葡萄引用：**81 → 60** 个不同名称（-21：14 新品种 + alvarinho/cannonau/aragonez/pinot grigio/lemberger/cariñena/glera-prosecco 等变体）。

剩余 ≥2x 缺口（后续批次候选）：weissburgunder (pinot blanc)、kadarka、plavac mali、vidal、koshu、rebula (ribolla gialla)、teran、pais (country)。

**歧义通用名跳过并记录**（不诚实归档）：裸 `muscat`（Rutherglen/Constantia——家族名，无单一对应品种）、`muscadelle`（Rutherglen 语境歧义）、裸 `torrontés`（Riojano/Sanjuanense/Mendocino 三重歧义）。

其余 1x 引用为单点缺口（zinfandel、mourvèdre、aglianico、dolcetto、primitivo、negroamaro、silvaner、savagnin、poulsard、vermentino、furmint、rkatsiteli、saperavi、pinotage 等）——留作批次 2。

### 5. 测试（+13：308 总通过）

`tests/test_signature_grapes_batch1.py`：14 品种存在/verified/evidence 含日期、VIVC 块形状 + **无虚构亲本约束**（未记录 ⇒ full_pedigree=false）、接线目标实体存在、结构级别引擎归一化抽查（barbera/corvina/carignan/gamay）、CJK 剥离修复回归（含 ALIASES 后行为 `Shiraz（澳洲语境）→ syrah`）、既有失败引用解析、导出集成、加载器注册。

## 全链路验证

| 步骤 | 结果 |
|------|------|
| `python3 -m unittest discover -s tests` | **308 通过**（295 → +13） |
| `cd apps/site && npm test` | 0 fail |
| `npx astro check` | 0 warnings / 8 hints（与基线一致） |
| `SITE_BASE=/uWine npm run build` | **701 页**（687 → +14 品种页） |
| `python3 scripts/check_links.py apps/site/dist` | **27,922 链接，0 断链** |
| `python3 -m pipelines.cli validate` | OK |
| 继承抽查 | 见上（porto/amarone/barbera-asti/morgon/jerez） |

## 边界与未做

- Wikipedia 匿名 API 触发 429 限流（Garganega/Barbera/Palomino/Touriga Francesa 首轮失败）→ 等待限流窗口后以 8s 间隔重试全部成功；无内容缺失。
- Carignan 起源国双口径（Wikipedia 西班牙 vs VIVC FRANCE）、Touriga Franca 亲本名双记录——均并存披露，不裁决。
- Gamay 亲本为 VIVC 单源（条目摘录未载杂交）——evidence 显式标注。
- Montepulciano tannin「中」为综合判断而非条目原文级别——evidence 显式披露。
- OIV 公顷数仍不可得（页面 bot-shell）；未虚构任何面积数字（Corvina/Carignan 面积均引 Wikipedia 条目内数据并注明年份）。
- 剩余 60 个未解析名称按上节分层处理；批次 2 候选已列。

## 提交

- fix: strip CJK parentheticals in grape-name normalization + Cannonau synonym (Phase A)
- feat: 14 European classic signature varieties — Wikipedia+VIVC dual-source verified, network wired (Phase B)