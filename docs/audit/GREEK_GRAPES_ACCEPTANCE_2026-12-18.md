# 验收报告：希腊葡萄品种集成（2026-12-18）

## 范围

为补齐大师班素材（Zhu_Bao_md 希腊 masterclass）中提及但种子数据缺失的希腊品种，新增 9 个葡萄品种档案并接入全站。

## 交付内容

### 1. 数据：`data/seed/grapes-greece.json`（新文件，9 品种）

| 品种 | 颜色 | VIVC | Wikipedia | 核验状态 |
|------|------|------|-----------|----------|
| Agiorgitiko 阿吉吉提科 | red | #102 ✅ | ✅ | verified（双源） |
| Xinomavro 希诺玛罗 | red | 搜索未命中 | ✅ | verified（单源，已披露） |
| Moschofilero 莫斯霍菲莱罗 | pink | #8068 ✅ | ✅ | verified（双源） |
| Savatiano 萨瓦蒂亚诺 | white | 搜索未命中 | ✅ | verified（单源，已披露） |
| Vilana 维拉纳 | white | #13078 ✅（ALBANELLO X ?，full pedigree） | ✅ | verified（双源） |
| Roditis 罗提提斯 | pink | #10141 ✅ | ✅ | verified（双源） |
| Mandilaria 曼迪拉利亚 | red | #7300 ✅ | ✅ | verified（双源） |
| Mavrodaphne 马夫罗达芙妮 | red | #7528（MAVRODAPHNI）✅ | ✅ | verified（双源） |
| Malagousia 马拉古西亚 | white | 搜索未命中 | ✅ | verified（单源，已披露） |

核验方法（与 R40 标准一致）：
- **Wikipedia**：英文条目全文锚点核验（条目存在 + 英文名出现在正文），逐条记录于 `data/raw/grape-verification-greece.json`。
- **VIVC**：vivc.de 护照数据库，headless 浏览器表单检索（leitname 字段）+ 直接抓取护照页。6/9 命中；Xinomavro/Savatiano/Malagousia 多拼写变体检索均未命中（可能以异名登记或未收录），**维持 Wikipedia 单源核验并在 verification_evidence 中显式披露**，不虚构 VIVC 记录。
- VIVC 字段（prime name、果皮颜色、起源国 GREECE、种、标记确认亲本）按既有 TS 接口形状写入 `vivc` 对象，详情页自动渲染「VIVC 一手源记录」块。
- Moschofilero/Roditis 的 VIVC 果皮颜色为 ROSE（粉红），据此将 color 字段对齐为 `pink`。

### 2. 加载器：`apps/site/src/lib/data.ts`

- `getGrapes()` 新增读取 `grapes-greece.json`（36 → 45 品种）。
- `SommelierCandidate.color` 枚举扩展 `'pink'`。

### 3. 侍酒师引擎：桃红类别支持

- `pipelines/sommelier/recommendation.py`：`_derive_pairings` 将 pink 与 white 同等对待（桃红共享白葡萄酒配餐域）。
- `tests/test_sommelier_export.py`：颜色枚举契约扩展 `pink`。
- `SommelierApp.tsx`：候选徽章支持「桃红」；偏好过滤语义不变（选红/白不会 surfaced 桃红，符合直觉）。
- 重新导出 `sommelier-candidates.json` / `sommelier-advice.json`：181 候选（45 品种 + 136 产区），确定性输出。

### 4. 链接修复：国家实体路由

葡萄详情页「典型产区」卡片对国家实体（如 country-greece）原生成 `atlas/<id>/`，实际路由为 `atlas/country/<id>/`。已按 `entity_type === 'country'` 分支修复；全库扫描确认其余 `atlas/` 链接点（radar、history、atlas 子级）要么已有 country- 守卫，要么数据中不存在国家 id 引用。

### 5. 测试：`tests/test_zhubao_intake.py` 新增 TestGreekGrapes（4 例）

- 9 品种齐全、必填字段完整、typical_regions 全部指向已存在实体。
- ≥6 个 VIVC 记录形状正确（origin_country=GREECE、url 前缀、evidence 含 VIVC）。
- 全部 verified；无 VIVC 者必须披露单源限制。
- 加载器包含 grapes-greece.json。

## 验证结果（全部现跑）

| 项 | 结果 |
|----|------|
| `python3 -m unittest discover -s tests` | **282 通过，0 失败** |
| `npx astro check` | 0 errors / 0 warnings |
| `SITE_BASE=/uWine npm run build` | **683 页**（+9 品种详情页） |
| `python3 scripts/check_links.py apps/site/dist` | **27,098 链接，0 断链** |
| `python3 -m pipelines.cli validate` | OK |
| 渲染抽查 | agiorgitiko 页国家链接正确；vilana 页 VIVC 块含 ALBANELLO X ?（full pedigree）；桃红徽章进入候选导出 |

## 未做 / 边界

- **OIV 一手复核**仍为后续升级路径（与既有品种一致，evidence 中注明）。
- Xinomavro/Savatiano/Malagousia 的 VIVC 缺失**不填补、不推测**；若未来以异名命中可升级。
- 希腊产区实体（Mantinia、Patras 等）尚未建档，品种页仅链接现有 country-greece / appellation-nemea / region-naoussa / region-santorini。
- 大师班正文中提及的品种风味描述未逐条回填到品种档案（避免把演示口径当事实；档案风味字段沿用通则级描述并标注「演示口径」）。

## 提交

- feat: 希腊葡萄品种集成（9 品种，Wikipedia+VIVC 双源核验，桃红类别支持，国家链接修复）