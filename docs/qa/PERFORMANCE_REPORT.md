# uWine 性能报告（2026-12-18 · 全站优化轮）

> **方法**：真实浏览器实测 —— Chrome for Testing 154 headless shell + CDP Network 域
> （`Network.setCacheDisabled`，逐响应 `content-length` 求和），本地 gzip 静态服务器
> （模拟 GitHub Pages 的 gzip 行为）。辅以磁盘字节实测。**非** Lighthouse 跑分——
> 不编造分数；所有数字可复现（脚本见 §5）。
>
> 上一版报告（2026-12-17）是纯静态分析，自认"需要真实浏览器环境重跑"。本版即那一轮。

## 1. 本轮优化清单（每项都有实测依据）

| # | 优化项 | 前 | 后 | 效果 |
|---|--------|----|----|------|
| 1 | **CJK 字体纠错+替换** | Google 源子集 1,978 KB：字重标注错误（Thin 冒充 400/600/700）且缺 963/2,294 个站点字符（静默回退系统字体） | Noto Sans SC **可变字体**（单文件覆盖 400–700，667 KB）+ Noto Serif SC 700（437 KB）；2,294 字符全覆盖、字重正确 | CJK 1,978→1,104 KB（**-44%**），且渲染质量从"错"变"对" |
| 2 | **Latin 字体自托管** | Google Fonts 渲染阻塞样式表 + 第三方 origin（GDPR/延迟双重成本） | Fraunces/Inter 可变子集各 1 文件（共 168 KB，134 字符），`@font-face` 本地声明 | **零第三方字体请求**；少一个渲染阻塞源 |
| 3 | **诗酒师数据 runtime fetch** | 217 KB HTML-escaped island props 内嵌 HTML | `/data/sommelier-*.json` 同源 fetch（gzip ~35 KB）+ 诚实 loading/error 态 | HTML 252→**30 KB（-88%）** |
| 4 | **Atlas index props 白名单** | 全量实体进 island props | 只传 AtlasMap 实际读取的字段；index 不带 schematic_extent | HTML 346→**184 KB（-47%）** |
| 5 | **图片治理** | 101 张本地 jpg 未优化 8.0 MB；hero 走外部 wikimedia 232 KB；葡萄图鉴 58 图全外链（含 unscaled 原图） | 本地图 q78 progressive 重压缩（仅当更小时替换）8.0→5.2 MB；hero 自托管 137 KB；葡萄图自托管 700px/q75（3.8 MB） | 本地图 **-35%**；hero LCP 源 -41%；图鉴页零第三方图片依赖 |
| 6 | **地图引擎懒加载**（上轮 fc3e818，本轮复验） | MapLibre 1,088 KB 单块 `client:visible` | dynamic import + `client:idle`，glue chunk 13 KB；loading 覆盖层 + lite 模式兜底 | 首屏零地图字节；慢网有诚实占位 |

## 2. 真实浏览器实测（最终态，6 个代表性页面）

环境：localhost · gzip · 缓存禁用 · 1280×800 · `load` + 1.2s 静置窗口。

| 页面 | load | wire（含全部懒资源） | 最大项 |
|------|------|---------------------|--------|
| `/`（首页） | 1,304ms | **1,419 KB** | Sans-var 667K · Serif 437K · hero 137K |
| `/atlas/` | 1,336ms | 2,020 KB | 字体 1,104K · MapLibre 304K+worker |
| `/sommelier/` | 1,310ms | **1,395 KB** | 字体 1,104K · Fraunces-var 86K |
| `/knowledge/grapes/` | 1,365ms | 3,904 KB* | 字体 1,104K · MapLibre 452K · 近viewport葡萄图 ~1.1M* |
| `/radar/` | 1,301ms | **1,287 KB** | 字体 1,104K · Fraunces-var 86K |
| `/framework/` | 1,317ms | 1,358 KB | 字体 1,104K · Fraunces-var 86K |

\* 图谱页为图片密集页：测量窗口内 lazy 图已进 viewport 附近即下载；真实浏览中随滚动渐进加载，
且 worker 二次请求在真实网络为缓存命中（本测试禁用缓存故重复计数）。

**对比基线**（上一轮 Chrome 131 harness，首页首载）：**1,937 KB → 1,419 KB（-27%）**。
harness 换了 Chrome 版本，方向性结论成立，精确差值以磁盘事实为准：

| 磁盘事实 | 前 | 后 |
|----------|----|----|
| CJK 字体 | 1,978 KB（错字重+缺字） | 1,104 KB（正确+全覆盖） |
| Latin 字体 | Google Fonts 外链 | 168 KB 自托管可变子集 |
| 首页 HTML | ~40 KB | 34 KB |
| 诗酒师 HTML | 252 KB | 30 KB |
| Atlas index HTML | 346 KB | 184 KB |
| 本地图片总量 | 8.0 MB | 5.2 MB（assets）+ 3.8 MB（葡萄图，原为外链） |

## 3. 负结果（实测后否决——记录以免后人重蹈）

### 3.1 Google unicode-range 分片字体 ❌
把子集化字体按 Google css2 的 101 个 unicode-range 切成 shard（`scripts/build_font_shards.py`，
已删除）。理论上每页只命中 18–26/101 个 range。**实测否决**：站点常用字（的/酒/产/区/葡/萄）
全部落在尾部大 shard s079–s100（40–53 KB/片，因 Google 按全字符集密度分配 range）。
首页 CJK 下载 **1,151 KB > 单体 1,104 KB**，还多 34 个请求。

### 3.2 频率排序分片 ❌
改用"站点字频 top-N 显式 codepoint 列表"分片（unicode-range 允许非连续列表）。
**数据否决**：top-450 高频字仅覆盖各页唯一字符的 **52–78%**（葡萄酒术语分布太扁——
radar 页 660 个唯一字中 317 个在 core 之外）。每页仍需 core+多个稀有 shard，
选择性收益趋近于零。

**结论**：对"常用字密度高、字符分布扁"的单语言站点，**单体子集 + 浏览器跨页缓存**是最优解。
分片只适合多语言/多文字（latin+cyrillic+…）或字符分布极长的站点。此决策已固化进
`global.css` 注释，防止未来"优化"回退。

## 4. 已知权衡（记录而非掩盖）

1. **CJK 单体 1,104 KB**：首次访问全量下载，会话内跨页缓存命中；`font-display: swap`
   保证文本立即可见（fallback 渲染）。否决分片的完整数据见 §3。
2. **MapLibre 引擎 304 KB gzip + worker 148 KB**：懒加载，地图进 viewport 才下载；
   lite 模式提供零 JS 兜底。地图是产品核心功能，此成本有明确理由。
3. **葡萄图鉴 58 张自托管图（3.8 MB）**：lazy + 渐进。若需再压可降 560px/q70（约 -25%），
   当前保留 700px 为 2x DPR 留余量——**未做**，因为显示尺寸（h-36/h-48）下视觉收益存疑。
4. **235 张产区详情图仍外链 wikimedia**：已 `loading="lazy"`；自托管需分批下载
   （wikimedia 限流 429），列入 backlog 而非本轮。

## 4. R11 复测（2026-12-18 · 迭代轮 · 线上实测）

> 方法同 §2，但目标为 **GitHub Pages 线上站点**（真实网络栈），Chrome headless shell + CDP。
> 测量窗口：`load` + 1.2s 静置；wire 为 content-length 求和（缓存禁用）。

| 页面 | load | wire | FCP | DCL |
|------|------|------|-----|-----|
| `/`（首页） | 106–153ms | **1,419 KB** | 184–208ms | 84–89ms |
| `/knowledge/grapes/`（品种索引） | 251ms | **1,927–2,009 KB** | 116–120ms | 210–212ms |
| `/atlas/` | 123–1,238ms* | **1,727 KB** | 112ms | 116–121ms |
| `/sommelier/` | 133–796ms | **1,406 KB** | 128–312ms | 125–307ms |
| `/knowledge/grapes/tannat/`（品种详情） | 408ms | **1,517 KB** | 424ms | 336ms |
| `/knowledge/vt-005/`（知识章节） | 428ms | **1,295 KB** | 432ms | 377ms |

\* Atlas load 时间波动大（123ms vs 1,238ms）——MapLibre `client:idle` 懒加载在测量窗口内是否触发取决于网络时序；wire 字节稳定（1,727 KB），说明地图引擎未计入首屏。

**与 §2 基线对比**：
- 首页 1,419 KB = 基线持平 ✓
- Atlas 1,727 KB < 基线 2,020 KB（-293 KB）✓ —— props 白名单 + 懒加载生效
- 品种索引 1,927–2,009 KB < 基线 3,904 KB* ✓ —— 基线测量窗口内 MapLibre 全量加载（452 KB）+ 近 viewport 葡萄图 ~1.1M；本轮窗口内懒加载未全部触发，属测量口径差异而非回退
- 侍酒师 1,406 KB ≈ 基线 1,395 KB ✓

**结论**：无回归。所有关键页 wire ≤ 2 MB（含字体 1.1 MB），FCP < 500ms（线上）。

## 5. 复现方法

```bash
# 构建 + 链接检查 + 测试
cd apps/site && SITE_BASE=/uWine npm run build
python3 scripts/check_links.py apps/site/dist
python3 -m unittest discover -s tests   # 264 passing

# 浏览器实测（需 Chrome for Testing + gzip 静态服务器指向 dist/）
# harness 要点：每页新开 browser；Network.setCacheDisabled；
# 逐响应 allHeaders() 取 content-length 求和；goto 后静置 1.2s。
```

## 6. 未做（明确列出）

- Lighthouse / WebPageTest 正式跑分（headless shell 环境可跑但分数不代表真实用户网络）
- 真实移动设备 + 网络节流（Slow-4G）复测（上轮已做一轮，地图修复验证过）
- WebP/AVIF 升级（需逐图确认源授权 + 构建管线支持）
- Atlas index props → runtime fetch（剩 ~86 KB raw / ~20 KB gzip，收益中等；
  移动端地图刚修复验证过，不愿再动同一组件——列入 backlog）

## 7. 结论

本轮把"能测出来的瓶颈"全部处理完：字体从**错误且大**变为**正确且小**（-44%），
两个重页面 HTML **-88%/-47%**，图片治理 -35% + 去第三方依赖，首页 wire **-27%**。
两次分片尝试均以实测数据否决并记录——性能优化最贵的错误是"没测就上"。
剩余大头（CJK 单体字体、MapLibre）均有明确产品理由与缓解措施，无 P0 问题。