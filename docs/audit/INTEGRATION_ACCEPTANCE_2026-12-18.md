# Zhu_Bao_md 集成验收报告（2026-12-18）

## 范围

将 `/home/hermes/BaiduNetdisk/Zhu_Bao_md/`（117 个 Markdown + 约 4,100 张图片，~1.07 GB）中经授权、可核验、非价格/非隐私的内容集成进 uWine 站点。处置记录：`docs/qa/zhu-bao-md-disposition.json`（18 publish-new / 51 already-built / 22 excluded-price-or-pii / 11 corrupted / 7 offtopic / 3 hold / 3 duplicate / 2 metadata-only）。

## 交付内容

### 1. 五家新酒庄（`data/seed/wineries-zhubao.json`）

| ID | 名称 | 父级 | 酒款数 | 图库 |
|----|------|------|--------|------|
| winery-zanatta-raffy | 瑞菲酒庄（阿根廷 Uco Valley；文件名误标智利，按内容归类） | region-uco-valley | 风格描述 1 条 | 4 图 |
| winery-ctp-wines | CTP 酒庄（智利，2005 创立） | country-chile | 9 | 4 图 |
| winery-omina-romana | 奥米纳罗马纳（意大利拉齐奥，2004） | country-italy | 7 | 3 图（源图分辨率有限，已披露） |
| winery-terrapura | Terrapura（智利，马普切叙事） | country-chile | 9 | 2 图 |
| winery-stonefish | 石鱼国际（澳大利亚，2000） | country-australia | 9 | 4 图 |

全部 `verification_status: pending`、`source_ids: ["src-user-docs"]`、自述数字标注「自述」、无价格/联系方式。Stonefish 创始人姓名资料内前后不一致（彼得.巴伯 / Peter Papanikitas）已显式披露待核；Terrapura 办公地址（Av. Vitacura + 电话）按隐私规则排除。

### 2. 资料库频道（`/knowledge/library/`，12 条）

- **技能**：阅读酒标（七国等级+酒标实例，肖建平 2012 讲义）、酒瓶状况代码与液面判读
- **产区**：意大利葡萄酒入门（2015 PPT，中英对照）、波特酒与杜罗河谷教程、希腊大师班（北京）、葡萄牙总览 EN/ZH（WOP 官方册）
- **学习资源**：WSET Diploma Unit 3 历年试题主题索引、加强酒词条索引、复习方法与参考书目（含 4 张授权手抄笔记图）
- **参考书目**：Sotheby's Wine Encyclopedia 第四版（2005）、Jackson《Wine Tasting》第一版（2002）——仅书目著录+结构摘要

版权边界执行：WSET 页面仅发布归纳结构不复制试题原文；两本书扫描本仅书目条目，不转载正文；如意顶汇画册（78 图无文字层）HOLD 不发布。

### 3. 区域大师班补丁（`scripts/patch_region_masterclasses.py`）

- region-douro：年表 1678–2014、三子产区数据、片岩土壤、地块分级 A–F、法定品种、波特风格与 IVDP 规则
- country-portugal：250+ 品种、28 DOC、葡萄酒革命；**1754/1756 首个划定产区年份两说并存，标注不裁定**
- country-greece：OPE/OPAP/TO/OKP 分级、Assyrtiko/Agiorgitiko/Xinomavro、圣托里尼、Samos 1934、Tsipouro

国家页（`atlas/country/[id].astro`）新增大师班素材渲染区块；产区详情页补 grapes_note/styles_note。

### 4. 管线与测试

- `pipelines/cli.py` 新增第 6 步：content schema 校验、sidecar 存在性、PII/价格正则、等级纪律（A 须多源核验注记、B 须 official/professional 来源类型）
- `tests/test_zhubao_intake.py`：14 项测试（实体/父级/图库资产/无 PII/大师班补丁/资料库 sidecar/等级/WSET 索引边界/书目边界/路由/搜索索引/处置记录）

## 验证结果（全部现跑）

| 检查 | 结果 |
|------|------|
| `python3 -m unittest discover -s tests` | **278 通过**（新增 14） |
| `python3 -m pipelines.cli validate` | OK（14 sources, seed entities valid） |
| `npx astro check` | 0 errors / 0 warnings |
| `SITE_BASE=/uWine npm run build` | **674 页**（+40：5 酒庄 + 13 资料库路由） |
| `python3 scripts/check_links.py apps/site/dist` | **26,721 链接 0 断链** |
| CI（GitHub Actions） | CI / Link check / Deploy GitHub Pages 三项 **success**（ebdf920） |
| 线上抽查 | library 索引+详情 200；5 酒庄页 200（图库/待复核/酒款渲染确认）；country-portugal 大师班区块含「1754」「250+ 种」；search-index.json 含 12 条资料库条目 |

## 未发布项与原因

- 价格表（CTP PRICE LIST 2015 等）、联系方式、经销信息 → 隐私/商业规则排除
- 如意顶汇画册 78 图 → 无文字层，内容不可核验，HOLD
- 两书扫描本正文 → 版权边界，仅书目条目
- OIV 公顷数据 → 页面返回 bot-shell，未编造
- 希腊品种（Agiorgitiko/Xinomavro 等）入 grape seed → 需 Wikipedia+VIVC 交叉核验流程，本轮未做（大师班文本已承载）

## 提交

`ebdf920` feat: integrate Zhu_Bao_md intake — 5 wineries, library lane, masterclass patches（已推送 origin/main）
