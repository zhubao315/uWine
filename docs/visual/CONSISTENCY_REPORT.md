# 视觉一致性报告

> 由 `scripts/visual_consistency.py` 扫描源码生成；CI 执行 `--check`。
> 渲染层面的检查（唯一 h1、重复 id、横向溢出、JS 错误）由 Playwright 全站检查记录在轮次日志。

- 扫描文件：**87**
- 问题：**0**

| 类型 | 数量 |
|---|---:|

## 已登记例外

- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.
- `inline-hex` apps/site/src/components/AtlasMap.tsx — MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.

## 问题清单

无。所有页面源码使用设计令牌，无低于 AA 的文字透明度、无原始调色板类名、无重复 id 或多重 h1。
