# 验收报告：签名葡萄缺口批次 2（2026-12-18）

## 范围

补全剩余全部 ≥2x 引用缺口：新增 8 个品种（`data/seed/grapes-world.json`），使「被 ≥2 处产区/法定产区种子引用但无法解析」的名单只剩歧义通用名（裸 muscat——家族名，维持跳过并披露）。

## 交付内容

### 1. 八个新品种（全部 Wikipedia 全文锚点 + VIVC 护照交叉核验）

| 品种 | VIVC # | 关键锚点 |
|------|--------|----------|
| Pinot Blanc 白皮诺 | 9272 | Pinot Noir 点位突变；德国 5,540 ha（2018）/阿尔萨斯；「rather high in acidity」→ acidity 高 |
| Kadarka 卡达尔卡 | 5898 (KADARKA KEK) | **直接锚定种子引用**：公牛血 Bull's Blood of Eger/Szekszárd 重要成分；保加利亚 Gamza；「full taste」→ body 饱满 |
| Plavac Mali 普拉瓦茨·马利 | 9549 (CRNI) | Crljenak Kaštelanski（Zinfandel）× Dobričić——1998 UC Davis DNA 证实；Dingač/Postup/Dalmatian coast 锚点；「high tannins」→ tannin 高 |
| Vidal Blanc 维达尔 | 13047 | Ugni blanc × Rayon d'Or（**Wikipedia 与 VIVC marker 记录一致**）；Niagara Peninsula 冰酒支柱；acidity 高 |
| Koshu 甲州 | 6427 | 山梨甲州 Valley；vinifera×东亚天然杂交；柑橘/桃/茉莉；VIVC 果皮 ROSE → color=pink（Moschofilero 先例，白酿风格在 notes 披露） |
| Ribolla Gialla 里博拉·贾拉 | 10054 | 「in Slovenia it is known as **Rebula**」直接锚定种子引用；Brda/Vipava Valley；「light bodied, high acidity, floral」→ 全结构有原文 |
| Terrano 特拉诺 | 12374 | Slovene: Teran（PDO 名）；Refosco 家族（? × REFOSCO NOSTRANO，full pedigree）；**条目明示的同名冲突（克罗地亚 Istria 另一 Teran）已写入 origin 防混淆** |
| País 派斯 | 6860 (LISTAN PRIETO) | 「grown in Chile and Peru under the names Criolla and **Pais**」直接锚定 Biobío/Itata；2006 DNA 认定 = Listán Prieto；VIVC 无 PAIS 条目——以祖本记录锚定并披露 |

### 2. 诚实性纪律（延续批次 1）

- **VIVC 拼写未命中全部披露**：REBULA/TERAN/PAIS 三个 leitname 检索为空 → 分别经 RIBOLLA GIALLA/TERRANO/LISTAN PRIETO 匹配，vivc.note 逐条记录（测试断言防隐藏）。
- **生物型并存不裁决**：Plavac Mali CRNI vs SIVI、Kadarka KEK vs FEHER/PIROS、Terrano 起源国 ITALY vs Wikipedia「斯洛文尼亚-意大利」——note 字段披露。
- 结构级别仅填条目明示处；Terrano/Koshu/País 无结构原文 → 引擎中性默认。
- 匹配器无变音折叠 → 新增 ASCII 同义词 `Weissburgunder`/`Pais`/`Vidal`/`Teran`（均有 Wikipedia/VIVC 文本依据），种子引用字符串逐一实测解析。

### 3. 网络效果

- 未解析签名葡萄引用：**60 → 52** 个不同名称（-8；剩余含裸 muscat 歧义项 + 单点 1x 缺口）。
- 侍酒师导出：**207 候选**（199 → +8）；葡萄索引 68。
- 继承抽查实测：dingac-postup→tannin high、goriska-brda→light/high acidity、szekszard→body full、niagara→acidity high，全部与条目原文一致。

### 4. 测试（+12：320 总通过）

`tests/test_signature_grapes_batch2.py`：8 品种存在/verified/evidence、VIVC 块形状 + 无虚构亲本约束、接线目标实体存在、结构级别引擎归一化抽查（kadarka/plavac-mali/vidal/pinot-blanc/ribolla-gialla）、**Koshu color=pink 与 VIVC ROSE 对齐断言**、**披露约束断言**（REBULA/TERAN/PAIS miss + Terrano 同名冲突防丢失）、种子引用字符串经真实匹配器解析、导出集成、加载器注册。

## 全链路验证

| 步骤 | 结果 |
|------|------|
| `python3 -m unittest discover -s tests` | **320 通过**（308 → +12） |
| `cd apps/site && npm test` | 0 fail |
| `npx astro check` | 0 warnings / 8 hints |
| `SITE_BASE=/uWine npm run build` | **709 页**（701 → +8 品种页） |
| `python3 scripts/check_links.py apps/site/dist` | **28,275 链接，0 断链** |
| `python3 -m pipelines.cli validate` | OK |

## 边界与未做

- Wikipedia 429 限流再现（批次 1 同款）→ 逐页 + 8s 间隔重试全部成功。
- 裸 `muscat`（Rutherglen/Constantia）维持跳过：家族名无诚实单一对应；`muscadelle`/裸 `torrontés` 同前。
- 剩余 52 个未解析名称中 ≥2x 缺口已清零；余为 1x 单点缺口（zinfandel、mourvèdre、aglianico、dolcetto、primitivo、negroamaro、silvaner、savagnin、poulsard、vermentino、furmint、rkatsiteli、saperavi、pinotage 等）——批次 3 候选。
- Terrano 结构级别条目未载 → 中性；若未来取得 OIV/协会级结构数据可补。

## 提交

- feat(grapes): 8 remaining ≥2x gap varieties — Pinot Blanc/Kadarka/Plavac Mali/Vidal/Koshu/Ribolla Gialla/Terrano/País (batch 2)