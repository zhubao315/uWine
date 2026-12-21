# uWine 图片与内容许可治理

> 2026-12-21（R58）· 适用于 `apps/site/public/images/**`、`data/seed` 中的图片登记与站内展示。
> 逐图来源与许可见 `docs/visual/image-manifest.json`；Commons 元数据核对台账见 `data/seed/image-attribution.json`。

## 1. 原则

- **每张图片都有来源、作者、许可、署名**，缺一不可发布（`scripts/image_audit.py` 强制）。
- **公开可访问 ≠ 可再利用**。站内展示的许可不等于允许转载、商业使用或再分发。
- 不同许可分开记录：CC BY / CC BY-SA / CC0 / 公共领域 / 商业授权 / 用户授权材料，不混为一谈。
- AI 生成图不算摄影，不得冒充真实照片、历史文物或品种识别图。
- 付费与商业合作不改变图片署名与许可要求。

## 2. 当前资产分类与许可

| 资产 | 数量/范围 | 许可与署名 |
|---|---|---|
| 知识文章原创 SVG 图解 | 24 张 | uWine Knowledge Team · CC BY-SA 4.0 |
| 首页主视觉 | 1 张本地副本 | 来源 Wikimedia Commons，逐图保留作者与许可（页面下方常显署名） |
| 品种/产区真实摄影 | 174 张经 Commons 元数据核对 | 逐图 CC BY / CC BY-SA / CC0 / 公共领域；作者署名见登记表 |
| 酒庄图库（用户提供 PPT 拆解） | 少量 | 许可未登记，仅作酒庄档案展示，不得转载或再利用 |
| 资料库内容 | 16 条 | restricted / licensed，按条目登记；不等同于开放许可 |

许可分布（构建时统计）：CC BY-SA 4.0 / 3.0 / 2.5 / 2.0 / 1.0、CC BY 4.0 / 3.0 / 2.0、CC0、Public domain。**没有 NC（非商业）或 ND（禁止演绎）许可**；出现即 CI 失败。

## 3. 署名格式

- 可见文本：`图片：<作者> · <许可>`（品种卡片、图片页图注）。
- 详细页：作者 + 许可 + 原图页链接 + 条目来源。
- 装饰性图片（`alt=""`）不署名，但必须 `aria-hidden`。
- 作者未知时：保留来源页链接并注明「作者未提供」，不得编造作者。

## 4. Commons 元数据核对（R58）

`scripts/image_rights.py --write` 逐图查询 Wikimedia Commons `extmetadata`，核对记录许可与官方许可是否一致、作者是否可解析、是否出现 NC/ND。结果写入 `data/seed/image-attribution.json`（174 条、0 处许可不一致、1 条作者未提供）。

`--check` 完全离线：台账必须覆盖全部 Commons 登记图片，许可一致且在白名单内。作者缺失只有写明原因时才降为警告。

## 5. 商业使用

- CC BY / CC BY-SA / CC0 / 公共领域允许商业使用；CC BY-SA 要求相同方式共享，转载时须保留署名与许可。
- 用户提供材料、restricted/licensed 资料库条目：不得用于商业再分发，站内展示亦需授权。
- 商业合作前必须逐图确认，不以「站内已展示」作为授权证明。

## 6. 已知缺口（如实记录）

- 仓库根目录**尚无 LICENSE 文件**：项目整体授权需项目所有者决定；在此之前，各图片与内容的单独许可优先，默认不授予额外权利。
- 1 张图片（Sancerre）Commons 元数据未提供作者，只能署名来源页。
- 235 张 Atlas 图片为外链，未自托管；外链失效或来源变更需重新核对。
- 未做法律意见：本文件是工程治理记录，不是法律结论。

## 7. 更正与下架

- 发现错误：提交 GitHub Issue，附 `asset id`、页面 URL、问题与可核查来源。
- 版权投诉：附作品名、权利证明与联系方式；相关图片先停止展示，再核对。
- 更正保留历史记录，不静默改史。

## 8. 检查命令

```bash
python3 scripts/image_audit.py --check         # 登记、许可、重复、alt、尺寸
python3 scripts/image_rights.py --check        # Commons 台账（离线）
python3 scripts/image_variants.py --check      # WebP 变体
python3 scripts/a11y_image_audit.py --dist apps/site/dist --check   # 构建产物 alt/名称
```
