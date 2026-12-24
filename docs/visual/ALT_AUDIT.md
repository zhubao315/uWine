# 图片无障碍审计（alt / SVG 名称）

> 由 `scripts/a11y_image_audit.py` 对真实构建产物生成；CI 在构建后执行 `--check`，有问题即失败。

- 页面数：**1114**
- 问题数：**0**

## 规则

- `<img>` 必须有 `alt`；空 alt 仅允许用于显式装饰图（`aria-hidden` 或 `role=presentation`）。
- alt 不得是通用词（image/图片/示意图…）、文件名或单字。
- `role="img"` 的 SVG 必须有非空 `aria-label` 或可解析的 `aria-labelledby`；否则必须 `aria-hidden="true"`。
- `<input type="image">` 必须有 alt。

## 问题清单

无。所有图片都有可解释的替代文本或明确的装饰标记。
