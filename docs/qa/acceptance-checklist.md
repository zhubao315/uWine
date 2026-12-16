# uWine 验收清单（Acceptance Checklist）

> 2026-12-16（R39）。每轮发布前逐项过；「证据」列必须写实测来源，不得以源码推测冒充。

## A. 数据完整性（管线）

- [x] `python3 -m pipelines.cli validate` OK
- [x] `unittest discover -s tests` 全绿（70 项，含 R37 三项回归：加载器范围/指纹身份/dry-run 命令）
- [x] dry-run 退出 0 且**不写状态文件**（bookmark 时间戳不变）
- [x] 完整性检查未放宽；重复 ID 根因已修（样本加载器只读 `sample-*.json` 且要求 `source_id`）
- [ ] VIVC 一手核验入库（进行中，浏览器通道已打通）
- [ ] OIV 公顷数（源受阻，未录——不造假）

## B. 构建与链接

- [x] `astro check` 0 errors
- [x] 双基路径构建：`/`（本地/Docker）与 `/uWine`（GitHub Pages）均成功
- [x] `check_links.py` 零断链（最近一次 14,939 条）
- [x] 计数动态化：首页/知识页无硬编码实体数

## C. 信任与合规

- [x] 外部文本零 innerHTML 注入（搜索 DOM textContent；构建产物复核）
- [x] 状态徽章统一 StatusPill；资讯全部 S1 待核验明示
- [x] 样例数据不入搜索索引、徽标明示
- [x] Atlas 示意范围/图片授权/更新时间在详情页核验区块披露
- [x] BetterWine 排除项（价格/联系人/蒸馏物）未发布（disposition manifest 可查）
- [ ] 商标清查（CN/EU/US 9/35/41/42 类）——未完成，法国 U'wine 在先

## D. 视觉与交互回归

- [x] 多视口截图 QA：36 组合零溢出、零控制台错误、断点正确（`docs/ux/mobile-ux.md`）
- [x] 搜索键盘可达（`/` 唤出、方向键、Escape）
- [x] 移动端底栏五项 tap 达真实功能页
- [ ] 真机 iOS/Android Safari/Chrome 实测（无头环境不能替代；待设备）
- [ ] 屏幕阅读器全流程（NVDA/VoiceOver）——未做

## E. 部署

- [x] GitHub Actions 三工作流绿（CI / Link check / Deploy Pages，最近 commit 起）
- [x] 线上抽测 200 + 内容命中（导航/计数/搜索文案/Discovery 导入导出）
- [x] Docker 本地镜像重建并常驻（`uwine` :9989，restart unless-stopped）
- [ ] 域名 + HTTPS 绑定（未定域名；PAT 轮换待用户执行）

## F. 文档同步

- [x] 迭代日志 R36–R39（`docs/qa/iteration-log.md`）
- [x] IA 契约 / 设计系统入口 / 用户旅程 / 移动端契约 / 本报告
- [x] 过期审计文档加状态更新头（01/02/06/10/11/12）
