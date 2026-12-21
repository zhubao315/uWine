# uWine JS / CSS 体积预算

> 由 `scripts/js_budget.py` 对真实构建产物（`apps/site/dist`）测量生成；CI 构建后执行 `--check`（预算 + 按需加载规则），`--check-report` 额外校验本报告是否过期。
> 预算单位 KB（1024 字节）。超预算或重岛出现在错误页面即失败，不做静默豁免。

- 测量页面数：569 · JS 块数：13
- 基线日期：2026-12-21

## 1. 预算与实测

| 指标 | 实测 KB | 预算 KB | 结果 | 说明 |
|---|---:|---:|---|---|
| JS 总量 | 1485.8 | 1600 | ✅ |  |
| CSS 总量 | 108.3 | 120 | ✅ |  |
| 最大单块（maplibre-gl） | 1100.7 | 1150 | ✅ | MapLibre 懒加载，不进入首屏 |
| 岛/块 client | 210.5 | 230 | ✅ |  |
| 岛/块 SommelierApp | 72.1 | 80 | ✅ |  |
| 岛/块 TastingLab | 36.0 | 40 | ✅ |  |
| 岛/块 RadarExplorer | 10.7 | 12 | ✅ |  |
| 岛/块 AtlasMap | 15.2 | 20 | ✅ |  |
| 岛/块 GrapeExplorer | 12.4 | 15 | ✅ |  |
| 岛/块 VariableExplorer | 4.3 | 8 | ✅ |  |
| 岛/块 SiteSearch | 4.8 | 8 | ✅ |  |
| 岛/块 UserProfileSetup | 10.2 | 15 | ✅ |  |

## 2. 按需加载规则

| 岛/块 | 允许页面 |
|---|---|
| `maplibre-gl` | 任何页面都不得直接加载（仅动态 import） |
| `SommelierApp` | `sommelier/index.html` |
| `TastingLab` | `discovery/index.html` |
| `RadarExplorer` | `radar/index.html` |
| `GrapeExplorer` | `knowledge/grapes/index.html` |
| `VariableExplorer` | `framework/index.html` |
| `UserProfileSetup` | `sommelier/index.html` |

## 3. 各 JS 块

| 块 | KB |
|---|---:|
| `maplibre-gl` | 1100.7 |
| `client` | 210.5 |
| `SommelierApp` | 72.1 |
| `TastingLab` | 36.0 |
| `AtlasMap` | 15.2 |
| `GrapeExplorer` | 12.4 |
| `RadarExplorer` | 10.7 |
| `UserProfileSetup` | 10.2 |
| `index` | 8.0 |
| `SiteSearch` | 4.8 |
| `VariableExplorer` | 4.3 |
| `jsx-runtime` | 0.7 |
| `maplibre-gl-worker` | 0.1 |
