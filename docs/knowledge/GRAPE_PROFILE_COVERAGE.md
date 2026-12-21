# 葡萄品种档案覆盖率与缺口报告

> 由 `python3 pipelines/grape_coverage.py --write` 从 `data/seed/grapes-*.json` 自动生成，请勿手改。
> 计数口径与站点 `getGrapes()` 合并顺序一致（base 9 文件 → deep → pairing/serving 扩展）。

## 总览

- 品种总数：**108**（红 51 · 白 54 · 粉 3）
- 验证状态：verified 108
- 颜色字段：**108/108**（100%）
- 结构字段至少一项：**69/108**（63.9%；酸度 62 · 单宁 55 · 酒体 52）
- 香气描述：**74/108**（68.5%）
- 物候期：**36/108** · 深层感官数值：**36/108** · 配餐：**43/108** · 适饮温度：**38/108**
- VIVC 一手源记录：**72/108**

## 分来源覆盖

| 来源文件 | 品种 | 红/白/粉 | 结构 | 香气 | 物候 | 感官数值 |
|---|---:|---|---:|---:|---:|---:|
| grapes.json | 20 | 10/10/0 | 20 | 20 | 20 | 20 |
| grapes-new.json | 5 | 3/2/0 | 4 | 5 | 4 | 4 |
| grapes-sicily.json | 6 | 3/3/0 | 6 | 6 | 6 | 6 |
| grapes-betterwine.json | 6 | 1/5/0 | 6 | 6 | 6 | 6 |
| grapes-greece.json | 9 | 4/3/2 | 9 | 9 | 0 | 0 |
| grapes-classics.json | 14 | 10/4/0 | 8 | 8 | 0 | 0 |
| grapes-world.json | 8 | 4/3/1 | 5 | 3 | 0 | 0 |
| grapes-batch3.json | 14 | 7/7/0 | 5 | 11 | 0 | 0 |
| grapes-batch4.json | 26 | 9/17/0 | 6 | 6 | 0 | 0 |

## 缺口分布（按字段）

| 审计字段 | 已缺条目 | 覆盖率 |
|---|---:|---:|
| 结构（酸度/单宁/酒体） | 39 | 63.9% |
| 香气描述 | 34 | 68.5% |
| 物候期（发芽/转色/成熟） | 72 | 33.3% |
| 栽培特性 | 49 | 54.6% |
| 酿造/化学路径 | 0 | 100.0% |
| 深层感官数值 0–10 | 72 | 33.3% |
| 配餐方案 | 65 | 39.8% |
| 适饮温度 | 70 | 35.2% |

## 补齐口径（诚实边界）

1. **颜色字段**：108/108 已填写（红/白/粉），来源为各条目记录时的 VIVC 果皮色或 Wikipedia 表述；粉皮品种按 VIVC 记录标注并在条目 notes 说明酿造风格（如甲州）。
2. **结构字段（酸度/单宁/酒体）**：仅在公开来源**明确陈述**等级时写入（如 `high acidity`、`light-bodied`）。来源使用比较级、条件句、二选一表述（如 Kerner 相对 Riesling、Dolcetto「中等或明显偏低」）时保持空缺，由侍酒规则引擎按中性默认处理，不在档案中强行定级。
3. **香气描述**：仅当来源列出具体香气或品种典型描述时填写；空数组表示「来源未载」，页面显示「来源未载（缺口）」而不是留白或生成占位描述。
4. **物候、深层感官、配餐**：目前仅 36 个 Tier/深档案品种具备；其余品种属于「基础档案」，待拿到 OIV 描述符、VIVC 护照或产区官方资料后逐条补齐。
5. 本报告只统计字段覆盖，不评价品种优劣，也不生成综合评分。

## 逐品种缺口清单

| 品种 ID | 中文名 | 英文名 | 颜色 | 结构（酸/单/体） | 香气 | 缺口字段 |
|---|---|---|---|---|---|---|
| agiorgitiko | 阿吉吉提科 | Agiorgitiko | 红 | acidity:中-高 · tannin:中 · body:中-满 | 有 | 物候、感官数值、配餐、适饮温度 |
| aglianico | 阿利亚尼科 | Aglianico | 红 | acidity:高 · tannin:高 · body:饱满 | 有 | 物候、栽培、感官数值、适饮温度 |
| airén | 阿伊伦 | Airén | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| albarino | 阿尔巴利诺 | Albariño | 白 | acidity:高 · tannin:无 · body:轻至中 | 有 | — |
| alfrocheiro | 阿尔弗罗切罗 | Alfrocheiro | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| arinto | 阿林托 | Arinto | 白 | acidity:高 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| assyrtiko | 阿斯提克 | Assyrtiko | 白 | acidity:高 · tannin:无 · body:轻至中 | 有 | — |
| baga | 巴加 | Baga | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| barbera | 巴贝拉 | Barbera | 红 | acidity:高 · tannin:低 · body:饱满 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| blaufraenkisch | 蓝佛朗克 | Blaufränkisch | 红 | tannin:高 | 有 | 物候、感官数值、配餐、适饮温度 |
| boal | 博阿尔 | Boal | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| cabernet-franc | 品丽珠 | Cabernet Franc | 红 | acidity:高 · tannin:中 · body:轻至中 | 有 | — |
| cabernet-sauvignon | 赤霞珠 | Cabernet Sauvignon | 红 | acidity:中 · tannin:高 · body:中至重 | 有 | — |
| carignan | 佳丽酿 | Carignan | 红 | acidity:高 · tannin:高 | 来源未载 | 香气、物候、感官数值、配餐、适饮温度 |
| carmenere | 佳美娜 | Carménère | 红 | acidity:中 · tannin:中至高 · body:中至重 | 有 | — |
| carricante | 卡利坎特 | Carricante | 白 | acidity:高 · tannin:无 · body:中 | 有 | — |
| castelão | 卡斯泰朗 | Castelão | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| catarratto | 卡塔拉托 | Catarratto | 白 | acidity:中 · tannin:无 · body:中 | 有 | — |
| chardonnay | 霞多丽 | Chardonnay | 白 | acidity:高（凉爽产区）至中 · tannin:无 · body:轻至重（随产区/工艺） | 有 | — |
| chenin-blanc | 白诗南 | Chenin Blanc | 白 | acidity:高 · tannin:无 · body:中 | 有 | — |
| cinsault | 神索 | Cinsault | 红 | 来源未载 | 来源未载 | 结构、香气、物候、感官数值、配餐、适饮温度 |
| cortese | 科尔特塞 | Cortese | 白 | acidity:中 | 有 | 物候、栽培、感官数值、适饮温度 |
| corvina | 科维纳 | Corvina | 红 | acidity:高 · tannin:低 · body:轻至中 | 有 | 物候、感官数值、配餐、适饮温度 |
| dolcetto | 多切托 | Dolcetto | 红 | 来源未载 | 有 | 结构、物候、栽培、感官数值、适饮温度 |
| fernao-pires | 费尔朗·皮雷斯 | Fernão Pires | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| feteasca-neagra | 黑少女 | Fetească Neagră | 红 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| fiano | 菲亚诺 | Fiano | 白 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| frappato | 弗拉帕托 | Frappato | 红 | acidity:高 · tannin:低至中 · body:轻至中 | 有 | — |
| friulano | 弗留拉诺 | Friulano | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| furmint | 富尔民特 | Furmint | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| gamay | 佳美 | Gamay | 红 | acidity:高 | 有 | 物候、感官数值、配餐、适饮温度 |
| garganega | 加格内加 | Garganega | 白 | 来源未载 | 有 | 结构、物候、感官数值、配餐、适饮温度 |
| gewurztraminer | 琼瑶浆 | Gewürztraminer | 白 | acidity:低至中 · tannin:无 · body:中至重 | 有 | — |
| glera | 格莱拉 | Glera | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| graciano | 格拉西亚诺 | Graciano | 红 | acidity:中至高 · tannin:高 · body:中至饱满 | 有 | — |
| grenache | 歌海娜 | Grenache | 红 | acidity:低至中 · tannin:低至中 · body:中至重 | 有 | — |
| grillo | 格里洛 | Grillo | 白 | acidity:高 · tannin:无 · body:中 | 有 | — |
| gruner-veltliner | 绿维特利纳 | Grüner Veltliner | 白 | acidity:高 · tannin:无 · body:轻至重（CCC 级别随成熟度） | 有 | — |
| harslevelu | 哈尔斯莱维乌 | Hárslevelű | 白 | body:饱满 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| inzolia | 尹卓莉亚 | Inzolia | 白 | acidity:中 · tannin:无 · body:中 | 有 | — |
| kadarka | 卡达尔卡 | Kadarka | 红 | body:饱满 | 来源未载 | 香气、物候、栽培、感官数值、配餐、适饮温度 |
| kerner | 克内尔 | Kerner | 白 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| koshu | 甲州 | Koshu | 粉 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| macabeo | 马家婆 | Macabeo | 白 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| malagousia | 马拉古西亚 | Malagousia | 白 | acidity:中-高 · tannin:无 · body:中 | 有 | 物候、感官数值、配餐、适饮温度 |
| malbec | 马尔贝克 | Malbec | 红 | acidity:中 · tannin:中至高 · body:中至重 | 有 | — |
| malvazija-istarska | 伊斯特拉马尔瓦西娅 | Malvazija Istarska | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| mandilaria | 曼迪拉利亚 | Mandilaria | 红 | acidity:中 · tannin:中-高 · body:中-满 | 有 | 物候、感官数值、配餐、适饮温度 |
| marsanne | 马桑 | Marsanne | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| mavrodaphne | 马夫罗达芙妮 | Mavrodaphne | 红 | acidity:低-中 · tannin:中-高 · body:满 | 有 | 物候、感官数值、配餐、适饮温度 |
| melon-bourgogne | 穆隆·德·勃艮第 | Melon de Bourgogne | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| mencia | 门西亚 | Mencía | 红 | acidity:中至高 · tannin:中 · body:轻至中 | 有 | — |
| merlot | 梅洛 | Merlot | 红 | acidity:中 · tannin:中 · body:中至重 | 有 | — |
| montepulciano | 蒙特普尔恰诺 | Montepulciano | 红 | acidity:中等 · tannin:中 | 有 | 物候、感官数值、配餐、适饮温度 |
| moristel | 莫里斯特尔 | Moristel | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| moschofilero | 莫斯霍菲莱罗 | Moschofilero | 粉 | acidity:高 · tannin:无 · body:轻 | 有 | 物候、感官数值、配餐、适饮温度 |
| mourvedre | 慕合怀特 | Mourvèdre | 红 | tannin:高 · body:中 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| muscat-blanc | 小粒白麝香 | Muscat Blanc à Petits Grains | 白 | 来源未载 | 有 | 结构、物候、感官数值、配餐、适饮温度 |
| muscat-of-alexandria | 亚历山大麝香 | Muscat of Alexandria | 白 | acidity:中 · tannin:无 · body:中至丰满 | 有 | — |
| muscat-ottonel | 奥托内尔麝香 | Muscat Ottonel | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| nebbiolo | 内比奥罗 | Nebbiolo | 红 | acidity:高 · tannin:高 · body:中至重 | 有 | — |
| negroamaro | 内格罗阿马罗 | Negroamaro | 红 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| nerello-cappuccio | 内雷洛·卡普乔 | Nerello Cappuccio | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| nerello-mascalese | 内雷洛-马斯卡莱塞 | Nerello Mascalese | 红 | acidity:高 · tannin:中 · body:轻至中 | 有 | — |
| nero-davola | 黑珍珠 | Nero d'Avola | 红 | acidity:中 · tannin:中至高 · body:饱满 | 有 | — |
| pais | 派斯 | País | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| palomino-fino | 帕洛米诺·菲诺 | Palomino Fino | 白 | acidity:低 | 来源未载 | 香气、物候、栽培、感官数值、配餐、适饮温度 |
| pedro-ximenez | 佩德罗·希梅内斯 | Pedro Ximénez | 白 | 来源未载 | 来源未载 | 结构、香气、物候、感官数值、配餐、适饮温度 |
| perricone | 佩里科内 | Perricone | 红 | acidity:中 · tannin:中至高 · body:中 | 有 | — |
| pinot-blanc | 白皮诺 | Pinot Blanc | 白 | acidity:高 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| pinot-gris | 灰皮诺 | Pinot Gris | 白 | acidity:中 · tannin:无 · body:中至重 | 有 | — |
| pinot-meunier | 皮诺穆尼耶 | Pinot Meunier | 红 | 来源未载 | 来源未载 | 结构、香气、物候、感官数值、配餐、适饮温度 |
| pinot-noir | 黑皮诺 | Pinot Noir | 红 | acidity:高 · tannin:低至中 · body:轻至中 | 有 | — |
| pinotage | 皮诺塔吉 | Pinotage | 红 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| piquepoul-blanc | 白皮卡普 | Piquepoul Blanc | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、适饮温度 |
| plavac-mali | 普拉瓦茨·马利 | Plavac Mali | 红 | tannin:高 | 来源未载 | 香气、物候、感官数值、配餐、适饮温度 |
| posip | 波希普 | Pošip | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值 |
| poulsard | 普莉萨德 | Poulsard | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| ribolla-gialla | 里博拉·贾拉 | Ribolla Gialla | 白 | acidity:高 · body:轻 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| riesling | 雷司令 | Riesling | 白 | acidity:高 · tannin:无 · body:轻至中 | 有 | — |
| rkatsiteli | 晚红蜜 | Rkatsiteli | 白 | acidity:高 | 来源未载 | 香气、物候、栽培、感官数值、配餐、适饮温度 |
| roditis | 罗提提斯 | Roditis | 粉 | acidity:中 · tannin:低 · body:轻-中 | 有 | 物候、感官数值、配餐、适饮温度 |
| rondinella | 隆迪内拉 | Rondinella | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| sangiovese | 桑娇维塞 | Sangiovese | 红 | acidity:高 · tannin:中至高 · body:中 | 有 | — |
| saperavi | 萨佩拉维 | Saperavi | 红 | acidity:高 | 来源未载 | 香气、物候、栽培、感官数值、配餐、适饮温度 |
| sauvignon-blanc | 长相思 | Sauvignon Blanc | 白 | acidity:高 · tannin:无 · body:轻至中 | 有 | — |
| savagnin | 萨瓦涅 | Savagnin | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| savatiano | 萨瓦蒂亚诺 | Savatiano | 白 | acidity:中 · tannin:无 · body:轻-中 | 有 | 物候、感官数值、配餐、适饮温度 |
| scheurebe | 施埃博 | Scheurebe | 白 | acidity:中至高 · tannin:无 · body:中 | 有 | — |
| semillon | 赛美蓉 | Sémillon | 白 | acidity:中 · tannin:无 · body:中 | 有 | — |
| silvaner | 西万尼 | Silvaner | 白 | acidity:高 | 有 | 物候、栽培、感官数值、适饮温度 |
| syrah | 西拉 | Syrah | 红 | acidity:中 · tannin:高 · body:中至重 | 有 | — |
| tannat | 丹娜 | Tannat | 红 | tannin:高 | 来源未载 | 香气、物候、栽培、感官数值、配餐、适饮温度 |
| tempranillo | 丹魄 | Tempranillo | 红 | acidity:中 · tannin:中至高 · body:中至重 | 有 | — |
| terrano | 特拉诺 | Terrano | 红 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐 |
| torrontes-riojano | 特浓情里奥哈诺 | Torrontés Riojano | 白 | acidity:中至高 · tannin:无 · body:轻至中 | 有 | — |
| touriga-franca | 图尔加·弗兰卡 | Touriga Franca | 红 | 来源未载 | 有 | 结构、物候、感官数值、配餐、适饮温度 |
| touriga-nacional | 图尔加·纳西奥纳尔 | Touriga Nacional | 红 | tannin:高 | 有 | 物候、感官数值、配餐、适饮温度 |
| verdejo | 弗德乔 | Verdejo | 白 | acidity:高 · tannin:无 · body:轻至中 | 有 | — |
| verdicchio | 维蒂奇奥 | Verdicchio | 白 | acidity:高 | 有 | 物候、栽培、感官数值、适饮温度 |
| vermentino | 维蒙蒂诺 | Vermentino | 白 | 来源未载 | 来源未载 | 结构、香气、物候、栽培、感官数值、配餐、适饮温度 |
| vidal | 维达尔 | Vidal Blanc | 白 | acidity:高 | 来源未载 | 香气、物候、感官数值、配餐、适饮温度 |
| vidiano | 维迪亚诺 | Vidiano | 白 | acidity:中 | 有 | 物候、栽培、感官数值、配餐、适饮温度 |
| vilana | 维拉纳 | Vilana | 白 | acidity:高 · tannin:无 · body:轻 | 有 | 物候、感官数值、配餐、适饮温度 |
| viognier | 维欧尼 | Viognier | 白 | acidity:低至中 · tannin:无 · body:中至重 | 有 | — |
| xarello | 沙雷洛 | Xarel·lo | 白 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
| xinomavro | 希诺玛罗 | Xinomavro | 红 | acidity:高 · tannin:高 · body:中-满 | 有 | 物候、感官数值、配餐、适饮温度 |
| zinfandel | 仙粉黛 | Zinfandel | 红 | 来源未载 | 有 | 结构、物候、栽培、感官数值、配餐、适饮温度 |
