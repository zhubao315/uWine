# uWine Logo 定版资产（方向 A · u + Sunrise · 2026-12-15）

> 状态：**资产定版，尚未接入站点**（接入在 Round 04：替换现酒杯 Favicon、Header/Footer 换标）。名称保留裁决与残余风险见 `docs/legal/trademark-precheck.md` §7。

## 文件

| 文件 | 用途 |
|---|---|
| `mark.svg` | 独立图形标（彩色）：藤绿 u 容器 + 阳光金半圆日 + 墨色地平线 |
| `mark-mono.svg` | 单色（印刷/水印/单色场景） |
| `mark-reversed.svg` | 深色背景反白版（u 与地平线象牙白，太阳保持金） |
| `lockup.svg` | 横版组合：mark + `uWine` 字标 + `WINE INTELLIGENCE` 副标（全描边路径，无活文本依赖） |
| `lockup-reversed.svg` | 横版反白版（深色背景） |
| `app-icon.svg` / `favicon.svg` | 绿底圆角版（内容相同）：Favicon 与 App Icon 共用，16px 仍可辨 |
| `generate-lockups.py` | lockup 描边生成脚本（fontTools 逐字形路径），换授权字体后重跑复现 |
| `regression-sheet.png` | 全尺寸回归证据图（lockup 双版 + 128/64/32/16 阶梯） |

## 构造基线（不得擅改的几何）

64 网格；最大宽地平线 8–56（y=36，粗 4，圆端）；太阳半圆 r11 圆心 (32,36)；u 左右臂 x=15/49（粗 7，圆端），底弧 r17 至 y≈59.5。安全留白：四周 ≥12 单位（0.19×mark 宽），留白内不得放文字与图形。

## 使用规则

- **最小尺寸**：裸 mark ≥32px；<32px 一律用 `favicon.svg` 底色版；横版 lockup 宽 ≥96px。依据见 `regression-sheet.png` 实测阶梯（16px 裸 mark 仅剩色块）。
- **背景**：彩色版仅用于象牙白/白色/浅底；深色/墨底用 reversed；摄影图上须先加象牙白垫板或用 reversed，不得直接压图。
- **单色**：仅 `mark-mono.svg` 可单色使用；禁止自改太阳或地平线为第二色冒充单色。
- **禁例**：拉伸变形、改太阳为整圆/加光芒、给 u 加酒杯脚或葡萄串装饰、渐变填充、投影、换品牌色以外颜色、拆分地平线。
- **字标字体说明**：当前描边字形取自 DejaVu Serif Bold + DejaVu Sans（自由授权占位）。Round 04 字体冻结选定品牌衬线后，须以授权字体重新描边生成 lockup 并全量回归（生成脚本 `generate-lockups.py` 在本目录：fontTools 逐字形路径 + tracking；换字体文件路径与字号后重跑即可）。

## 验收记录

`regression-sheet.png`（2026-12-15 渲染）：lockup 彩/反白两版、mark 与 app-icon 的 128/64/32/16 阶梯。迭代中实测并修复的问题：副标字距溢出画布、反白版 u 色误设、阶梯行重叠——均已复测通过后定版。
