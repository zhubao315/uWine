# 图片工程验收报告

> 由 `scripts/image_acceptance.py` 从真实文件与登记表汇总；各审计的详细清单见
> `IMAGE_AUDIT.md`（资产）、`IMAGE_LICENSING.md`（版权）、`ALT_AUDIT.md`（无障碍）、`CONSISTENCY_REPORT.md`（视觉一致性）。

## 1. 结论：✅ 通过

- 图片资产登记、版权台账、WebP 变体三项机器审计全部通过。
- 摄影覆盖率仍然低（见第 3 节）：本环境无法核实新照片的品种对应关系，因此不批量导入、不用 AI 图冒充。

## 2. 资产清单

| 指标 | 数值 |
|---|---:|
| 资产条目 | 401 |
| 本地文件 | 148 |
| 仅外链（未自托管） | 253 |
| 格式 | {"svg": 30, "jpeg": 59, "webp": 59} |
| 分类 | {"scientific": 30, "editorial": 368, "hero": 3} |
| 状态 | {"completed": 30, "recorded": 355, "pending_review": 16} |

## 3. 覆盖率（真实计数）

| 内容 | 已覆盖 | 总数 |
|---|---:|---:|
| 葡萄品种 · 果串图 | 32 | 108 |
| 葡萄品种 · 叶片图 | 18 | 108 |
| 知识文章 · 至少一张已完成图解 | 24 | 24 |
| 产区 · 有图片档案 | 235 | 280 |
| 酒庄 · 有图片档案 | 18 | 107 |

## 4. 版权与署名

- Commons 元数据核对：**193** 张图片，许可不一致 **0** 处。
- 作者未提供且已记录原因：**1** 条。
- 没有 NC/ND 许可；逐图许可与署名见 `data/seed/image-attribution.json` 与页面图注。

## 5. 性能（WebP 变体）

- 源文件 **59** 个 → WebP 变体 **59** 个，合计缩小约 **1325 KB**。
- 压缩后无收益而保留原图回退：**1** 个源文件。
- Hero 与品种页使用 `<picture>` + `srcset/sizes`，其余图片懒加载并声明宽高。

## 6. 已知缺口（不隐藏）

- 酒庄图片 0/59、国家图片 0/26；235 张 Atlas 图片仍为外链，未自托管。
- 8 张品种图片因无法确认对应品种处于待复核（不展示）。
- 未生成 AVIF（环境无编码器）；WebP 变体需在作者机用 Pillow 生成，CI 只校验。
- 仓库根目录尚无 LICENSE，项目整体授权待所有者决定。
- 真实摄影的品种准确性需要人工看图确认；本环境只做文本与元数据核对。

## 7. 复现

```bash
python3 scripts/image_audit.py --check
python3 scripts/image_rights.py --check
python3 scripts/image_variants.py --check
python3 scripts/image_acceptance.py --check
```
