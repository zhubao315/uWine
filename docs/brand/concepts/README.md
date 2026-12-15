# uWine Logo 概念稿（Round 03 · 2026-12-15）

> 状态：**概念稿 v1/v2，未定稿**。`uWine` 名称经 Operator 裁决保留（`docs/legal/trademark-precheck.md` §7），正式商标清查仍建议执行。
> 规格：64×64 几何网格手写 SVG 路径；每方向含彩色 mark、单色 mark、横版 lockup（文字为活文本，定稿须转曲描边）。
> 色彩：Vine `#4F8066`｜Sun `#F2B544`｜Ink `#263A34`｜Leaf `#6FA287`｜Ivory `#FFF8EC`（`docs/brand` 规范见 vault `uWine-品牌视觉升级方案` §2/§4）。

## 三方向与实测结论（渲染接触表见 `preview/`）

| 方向 | 构造 | 128px | 64px | 32px | 16px | 性格 |
|---|---|---|---|---|---|---|
| **A · u + Sunrise**（`A-sunrise/`） | 线条 u 容器（描边 7）、金色半圆日（r11）坐在墨色地平线（y=36）上 | ✅ 日出可读 | ✅ | ✅ 半圆可见 | ⚠️ 仅剩色块，靠 `favicon-A.svg`（绿底白 u）兜底 | 开放、编辑感、与「看见」呼应；地平线在臂外微露线头，可接受为贯穿地平线 |
| **B · u + Vine**（`B-vine/`，v2） | 线条 u + 右臂抽芽，v2 放大叶片（带叶脉） | ✅ 叶片可读 | ✅ | ⚠️ 叶仅剩小钩 | ❌ 叶消失，仅剩问号钩 | 自然生长感最强；小尺寸先天弱，Favicon 须简化版（放大叶或去叶）——v1 曾读作蛇头，已迭代淘汰该形态 |
| **C · u + Horizon**（`C-horizon/`，v2） | 实心 u 容器 + 贯穿金色地平线条 + 条上半圆日 | ✅ 日落感成立 | ✅ | ✅ 最粗壮可读 | ⚠️ 色块 | 识别度/小尺寸最稳；性格偏「容器+落日」，编辑气质弱于 A |

横版组合：Mark + `uWine` 衬线字标 + `WINE INTELLIGENCE` 副标（`preview/lockup-A-preview.png` 为本机衬线字体合成预览，仅供评审比例；SVG lockup 中的 `<text>` 在 ImageMagick 渲染器下错位，本环境未验证活文本渲染，**以浏览器打开 SVG 或定稿转曲为准**）。

## 推荐与下一步

- **推荐 A 为定版方向**：唯一同时承载 u 容器、太阳、地平线三要素且编辑感成立；小尺寸短板由 `favicon-A.svg` 方案（底色版）解决，16px 不用裸 mark。
- 定版流程（选向后）：① 矢量精修（统一描边端点、网格对齐、留白安全区）→ ② 字标转曲描边 → ③ 输出四件套（横版/独立标/App Icon/单色）与深浅底、16/32/64/128 全尺寸回归页 → ④ 入 `apps/site/public/` 并替换现酒杯 Favicon（Round 04 组件批内执行，本轮不改站点）。
- B/C 保留为备选：若评审更重小尺寸粗壮度选 C；若更重自然叙事选 B 并接受 Favicon 简化规则。

## 文件清单

```
A-sunrise/  mark.svg  mark-mono.svg  lockup.svg
B-vine/     mark.svg  mark-mono.svg  lockup.svg   (v2 几何)
C-horizon/  mark.svg  mark-mono.svg  lockup.svg   (v2 几何)
favicon-A.svg
preview/    contact-sheet-marks.png  size-ladder.png  contact-sheet-v2.png  lockup-A-preview.png
```
