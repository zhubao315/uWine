# uWine 移动端 UX 契约（Mobile UX）

> 2026-12-16（R39）。含实测证据：Playwright + chrome-headless-shell 159，本地 Docker 实例 `http://127.0.0.1:9989`。

## 断点契约

| 视口 | 顶部主导航 | 底部导航 | body 下边距 |
|---|---|---|---|
| ≥1024（lg） | 显示（flex-nowrap 不折行） | 隐藏 | 0 |
| <1024 | 隐藏 | 显示（fixed 底栏，5 项） | `pb-16` 防遮挡 |

R39 修正：原断点 md(768) 导致 768–1024 中屏顶栏折行/底栏并存；现统一 lg。实测 768 与 390 均只有底栏，1024/1440 均只有顶栏（36 组合 Counter 验证）。

## 底栏五项

首页 `/` · 情报 `/radar/` · 产区 `/atlas/` · 知识 `/knowledge/` · 品鉴 `/discovery/`。
「我的」不在底栏（页脚入口），避免占位空页；「品鉴」直达真实功能页。

## 实测结果（2026-12-16，9 页 × 4 视口 = 36 组合）

页面：首页/知识/Atlas 索引/西西里详情/托尔勒酒庄详情/品鉴实验室/Radar/Verdejo 品种/12 变量框架。

| 检查项 | 结果 |
|---|---|
| 横向溢出（scrollWidth − innerWidth） | **36/36 = 0px** ✅ |
| 控制台错误 / pageerror | **0** ✅ |
| 断点导航切换 | 1440/1024 顶栏 flex、底栏 none；768/390 顶栏 none、底栏 block ✅ |
| 底栏贴视口底（fixed） | 390 全部 `bottomAtViewportBottom: true` ✅ |
| 搜索交互（1440，按 `/` 唤出） | 「波尔多」6 条结果，五类齐全，键盘 ArrowDown/Escape 正常 ✅ |
| 移动端「品鉴」tap（390） | 跳转 `/discovery/` 且品鉴表单存在 ✅ |
| MapLibre 地图渲染 | 无头环境（swiftshader）正常：示意色块 + 酒庄金点可见 ✅ |

截图存于运行环境 `/tmp/uwine-qa/shots/`（36 张 + 搜索 + tap 共 38 张；临时目录，不入库——如需归档拷贝至 `docs/brand/regression-2026-12-16/`）。

## 已知移动端约束（如实）

- AtlasMap 在 390 宽下高度有限，缩放交互依赖双指手势；未做专门移动手势优化。
- Radar 宽表已在 Round 06 卡片化；本轮时间线列表在 390 下无溢出（实测）。
- 字体子集未覆盖字符回落系统栈（CJK 2.0MB 子集策略，见 design-tokens §2）。

## 复测方法

```bash
# 需要 chrome-headless-shell + playwright-core（/tmp/vivc-probe/node_modules）
LD_LIBRARY_PATH=/tmp/chromelibs/usr/lib64 node /tmp/uwine-qa/qa.mjs > report.json
python3 -c "import json; ..." # 见 qa.mjs 内报告结构
```
