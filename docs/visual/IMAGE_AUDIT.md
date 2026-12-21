# uWine 图片资产审计

> 由 `scripts/image_audit.py` 从真实文件与既有登记表生成；硬错误会让 CI 失败，警告逐条列出。
> 统一清单：`docs/visual/image-manifest.json`（派生文件，不手工编辑）。

- 资产条目：**327**（本地 83 · 仅外链 244）
- 格式：{"svg": 24, "jpeg": 59}
- 状态：{"completed": 24, "recorded": 286, "pending_review": 8, "planned": 9}
- 分类：{"scientific": 33, "editorial": 293, "hero": 1}
- 许可：{"CC BY-SA 4.0": 99, "CC BY-SA 3.0": 109, "Public domain": 63, "CC BY 4.0": 2, "CC BY 2.0": 10, "CC BY-SA 2.0": 20, "CC0": 14, "CC BY-SA 2.5": 2, "CC BY 3.0": 7, "CC BY-SA 1.0": 1}
- 硬错误：**0** · 警告：**243**

## 1. 覆盖率

| 指标 | 已覆盖 | 总数 |
|---|---:|---:|
| 葡萄品种 · 果串图 | 22 | 108 |
| 葡萄品种 · 叶片图 | 13 | 108 |
| 知识文章 · 至少一张已完成图解 | 24 | 24 |
| 产区 · 有图片档案 | 235 | 280 |
| 酒庄 · 有图片档案 | 0 | 59 |

## 2. 硬错误

无。

## 3. 警告（按类型汇总，最多列 30 条）

- external-only image × 235
- pending review × 8

<details><summary>逐条警告</summary>

- atlas-image-appellation-pauillac: external-only image (not self-hosted)
- atlas-image-appellation-margaux: external-only image (not self-hosted)
- atlas-image-appellation-saint-estephe: external-only image (not self-hosted)
- atlas-image-appellation-saint-julien: external-only image (not self-hosted)
- atlas-image-appellation-pessac-leognan: external-only image (not self-hosted)
- atlas-image-appellation-saint-emilion: external-only image (not self-hosted)
- atlas-image-appellation-pomerol: external-only image (not self-hosted)
- atlas-image-appellation-graves: external-only image (not self-hosted)
- atlas-image-appellation-cote-de-nuits: external-only image (not self-hosted)
- atlas-image-appellation-cote-de-beaune: external-only image (not self-hosted)
- atlas-image-appellation-gevrey-chambertin: external-only image (not self-hosted)
- atlas-image-appellation-vosne-romanee: external-only image (not self-hosted)
- atlas-image-appellation-puligny-montrachet: external-only image (not self-hosted)
- atlas-image-appellation-meursault: external-only image (not self-hosted)
- atlas-image-appellation-volnay: external-only image (not self-hosted)
- atlas-image-appellation-pommard: external-only image (not self-hosted)
- atlas-image-appellation-maconnais: external-only image (not self-hosted)
- atlas-image-appellation-cote-chalonnaise: external-only image (not self-hosted)
- atlas-image-appellation-hermitage: external-only image (not self-hosted)
- atlas-image-appellation-cote-rotie: external-only image (not self-hosted)
- atlas-image-appellation-chateauneuf-du-pape: external-only image (not self-hosted)
- atlas-image-appellation-gigondas: external-only image (not self-hosted)
- atlas-image-appellation-condrieu: external-only image (not self-hosted)
- atlas-image-appellation-crozes-hermitage: external-only image (not self-hosted)
- atlas-image-appellation-pouilly-fume: external-only image (not self-hosted)
- atlas-image-appellation-vouvray: external-only image (not self-hosted)
- atlas-image-appellation-muscadet: external-only image (not self-hosted)
- atlas-image-appellation-saumur: external-only image (not self-hosted)
- atlas-image-appellation-anjou: external-only image (not self-hosted)
- atlas-image-appellation-morgon: external-only image (not self-hosted)
- …共 243 条

</details>
