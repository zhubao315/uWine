# uWine Logo 定版资产（酒瓶方向 V1c · 2026-12-16）

> 状态：**定版并已接入站点**（BrandMark 组件 + Favicon，部署见 PRODUCTION.md）。取代 A 方向线条标（旧稿保留于 `docs/brand/final/` 与 `docs/brand/concepts/`）。
> 构造：波尔多比例瓶身（藤绿填充）、金箔帽、瓶内金色半圆日 + 两行葡萄园行线。网格 64，瓶身 x≈16.5–47.5、y 3–57，对称校正完毕。

## 文件

| 文件 | 用途 |
|---|---|
| `mark.svg` | 主图形标（全元素） |
| `mark-sm.svg` | 小尺寸简化版（<32px：仅剪影 + 金箔，去日出与行线） |
| `mark-mono.svg` | 单色版 |
| `mark-reversed.svg` | 深色背景反白版 |
| `lockup.svg` / `lockup-reversed.svg` | 横版组合（字标全描边，DejaVu 占位，见 `generate-lockups.py`） |
| `app-icon.svg` / `favicon.svg` | 墨底圆角版（内容相同）：浏览器标签 16px 实测可辨 |
| `regression-sheet.png` / `size-ladder.png` | 验收证据（双版横版 + 128/64/32/16 阶梯） |

## 使用规则

- 最小尺寸：全元素 mark ≥32px；16–31px 用 `mark-sm.svg`；Favicon 用底色版。
- 安全留白：瓶身外扩 ≥10 单位（0.16×宽）不得放文字与图形。
- 禁例：改瓶型比例、去金箔另加装饰、太阳改整圆/加光芒、行线改竖线、渐变与投影、自改品牌色。
- 站内接入点：`BrandMark.astro`（Header/Footer，含 clip 唯一 ID）、`apps/site/public/favicon.svg`。
