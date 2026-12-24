# uWine 下一代审计（Phase 0）

- 日期：2026-12-21
- 基准：`main` @ `4d69ef5`（R58），工作分支 `astro7-2026-12-21`
- 方法：仓库结构与源码阅读 + 本地构建/测试实测 + 页面静态扫描（不联网抓取全站）
- 证据等级：✅ 实测 / 📄 代码 / 📚 仓库文档 / ❓ 未验证

## 0. 一句话结论

uWine 已经是「有产品、有数据契约、有测试、有治理文档」的完整垂直产品地基，但**可信内容覆盖率、真实情报、模型能力、品牌与许可**仍是下一阶段的主要瓶颈。技术栈升级（Astro 7）可以在不改业务代码的前提下完成；内容与数据质量不能用「页面数量」代替。

## 1. 仓库盘点（✅ 结构实测）

| 层 | 路径 | 规模 |
|---|---|---|
| 站点 | `apps/site/` | 25 个 Astro 页面模板 → 569 个静态页面；36 个组件；React islands |
| 数据契约 | `schemas/` | 13 个已登记 Schema（含实体、来源、证据、信号、价格观察、关系注册表） |
| 数据 | `data/` | 152 个文件（sources registry、seed、curated、examples、raw、intelligence） |
| 情报管线 | `pipelines/` | 104 个 Python 文件，约 17k 行（collectors / normalizers / entity_resolution / verification / signals / sommelier / reports） |
| 测试 | `tests/` + `apps/site/tests/` | 72 个 Python 测试文件；15 个 Node 测试文件 |
| 文档 | `docs/` | 112 份 Markdown（产品、架构、治理、方法论、radar、sommelier、视觉、性能、QA） |
| 技能 | `skills/ai-sommelier/` | SKILL.md + references + workflows + templates + examples + eval cases |
| 集成 | `integrations/ulife/` | 私有知识导出契约（不提交 Vault 内容） |

## 2. 本地基线（✅ 实测，2026-12-21）

| 检查 | 结果 |
|---|---|
| `python3 -m unittest discover -s tests` | **895 tests, OK**（修复后；README 自动状态块原先落后 21 项，已用 `docs_check.py --write` 重新生成） |
| `npm test`（站点 Node） | **169 / 169 通过** |
| `npm run check`（astro check，Astro 5 基线） | 88 文件：0 errors / 0 warnings / 10 hints |
| `SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build` | **569 pages**，17.26s |
| Python 数据校验（测试内） | 14 sources、signal/evidence/price 样例、12 variables、seed entities 有效 |
| 治理报告 | current，所有检查通过 |
| 图片审计 | 383 个图片资产，无硬错误 |
| 关系报告 | current |
| 视觉漂移 | 87 个源文件，无漂移 |

## 3. 产品表面与能力边界（📚 仓库文档 + 📄 代码）

| 能力 | 状态 | 证据 |
|---|---|---|
| 葡萄酒知识库（品种/产区/酿造/历史） | 已交付 | `feature-status.yaml` knowledge 模块，maturity 8.2 |
| 12 Variables 方法论 | 已交付 | `data/curated/variables.json`、`docs/methodology/12-variables.md` |
| 产区 Atlas / 地图 | 已交付 | MapLibre + 分级展开；地图失败有列表回退（R27） |
| Wine Radar | 规则与样例已交付 | Source → Evidence → Event → Signal → Report；S3/S4 质量门槛 |
| AI 侍酒师（AI Sommelier） | 规则型本地引擎已交付；LLM 未接入 | `pipelines/sommelier/advisor.py`、`skills/ai-sommelier/` |
| 我的酒窖 / 品鉴 | 本地优先（localStorage / JSON 导入导出） | `feature-status.yaml`：云同步不可用 |
| 标签识别 | **未配置** | 页面明确显示 model service not configured |
| 商家库存 SaaS / 在线交易 / 会员计费 | 未交付 | `ROADMAP.md`、`PRD.md` 明确 out of scope |
| 用户账户 | 未交付 | 同上 |

**判断**：能力边界写得比多数商业产品更诚实；风险在于页面和营销文案是否始终与这张表一致（需要定期对账，而不是一次性声明）。

## 4. 知识工程与数据治理

- ✅ Schema 2020-12 契约 + `verification_status` + 样例 `*_example` 标识。
- ✅ 来源登记 `data/sources/registry.yaml`，含权威等级与许可字段。
- ✅ 治理检查进入测试（governance report、relation report、image rights、visual drift）。
- 🟡 真实覆盖低：12-15 自评为「真实信号 0、已核验实体 0、来源核验 0/7」（`docs/audit/10-综合评分与问题优先级.md`）。R22–R58 增加了大量机制与样例，但**机制不等于真实数据**。
- 🟡 280 个「产区相关实体」需要区分国家 / 大区 / 法定产区，并标注边界精度（official / approximate / indicative）。

## 5. Wine Radar 情报体系

- 📄 结构完整：collectors → normalizers → entity_resolution → verification → signals → reports；有分级与质量门槛。
- ⚠️ 每日采集工作流 2026-12-21 失败（Radar daily collect，candidate only）。不影响站点，但需要告警与原因区分（源不可达 vs 代码错误）。
- 🟡 情报的价值取决于来源质量与人工审核。当前「样例信号」必须持续显式标注，不能在产品页上被读成真实市场判断。

## 6. AI 侍酒师

- 📄 规则引擎是单一事实源（`advisor.py`），站点导出 JSON；技能包有 82 个 eval case 与验证器。
- ✅ 边界表述清楚：本地关键词路由，明确「不是 LLM」；标签 OCR 显示未配置。
- ✅ 命名已统一为「AI 侍酒师 / AI Sommelier」（2026-12-24 完成；保留 `/sommelier/` URL）。
- P1：模型服务层（provider-agnostic、密钥只在服务端）是独立工程，不应与规则引擎混在一起承诺。

## 7. 我的酒窖与个人品鉴

- 📄 本地优先：品鉴记录、收藏、JSON 版本化导入导出、Markdown 报告、偏好画像的小样本保护。
- 🟡 没有账户与云同步，是**明确的产品边界**，不是缺陷；未来要同步时再引入 FastAPI/PostgreSQL 与权限设计。

## 8. SEO / 性能 / 无障碍（✅ 静态扫描，568 个 index.html）

| 检查 | 结果 |
|---|---|
| 缺 title / description / canonical | 0 / 0 / 0 |
| canonical 不在 `https://zhubao315.github.io/uWine` 下 | 0 |
| 缺 h1 / 多个 h1 | 0 / 0 |
| 缺 JSON-LD | 0 |
| 正文 < 400 字符（薄内容） | 0 |
| 重复 title / description | 0 / 0 |
| 首页初始 JS / CSS（未压缩字节） | 4,857 B / 37,958 B |
| 单页最大初始 JS / CSS | 4,857 B / 109,312 B |

说明：以上只证明「机械质量」合格，不证明每个页面都有独立搜索价值。569 页中大量实体页是否为薄内容，需要按内容而非字符数判断（Phase 7）。

- 🟡 构建默认 `SITE_URL` 曾回退到占位域名 `https://uwine.example`；已在 Astro 7 分支改为 `http://localhost:4321`（生产仍由 Pages 工作流传入正确值）。
- ❓ Lighthouse / 真机 / 读屏未在本轮验证；仓库已有性能预算文档与 R35 的 JS/CSS 预算机制。

## 9. 许可与品牌

| 项 | 状态（本次处理后） |
|---|---|
| 代码 | MIT（`LICENSE` 已改为纯 MIT 文本） |
| 方法论/原创内容 | CC BY-NC 4.0（`NOTICE`） |
| 第三方数据/图片 | 按来源许可（`registry.yaml` + `docs/data-governance/copyright.md`） |
| GitHub 许可识别 | 修复前 `NOASSERTION`（LICENSE 尾部附加了范围说明）；修复后预期为 MIT，**待推送后确认** ❓ |
| 商标 | `uWine` 仍是工作名；法国 `U'WINE SAS` 近似风险已记录；CN/EU/US 检索未完成 |

## 10. 技术栈与 Astro 升级（✅ 分支实测）

| 项 | 基线 | 分支 |
|---|---|---|
| Astro | 5.18.2 | **7.5.2** |
| @astrojs/react | 4.4.2 | **7.1.10**（peer: oxc-transform-react） |
| @astrojs/tailwind | 6.0.2 | **移除**（peer 只支持 Astro ^3–^5） |
| Tailwind | 3.4.17（经 PostCSS） | 3.4.17 不变 |
| React | 19.3.1 | 19.3.1 |
| MapLibre | 6.22 | 6.22 |

升级后实测：

- `astro check`：0 errors / 0 warnings / 10 hints（与基线相同）。
- 构建：**569 pages**，13.03s（更快）。
- Node 测试：**169/169**。
- canonical 与基线一致；`uwine.example` 在产物中出现 0 次；Tailwind 变量仍在 CSS 产物中。

详见 `docs/development/astro7-migration.md`。

## 11. 风险与优先级

### P0（发布信任）

1. **商标清查**：域名 / Logo / 商业推广前完成 CN/EU/US 检索（Phase 9）。
2. **许可表达**：LICENSE 纯 MIT + NOTICE 范围说明（已改）；推送后确认 GitHub 识别。
3. **真实内容覆盖**：把「页面数 / 样例数」与「已核验实体 / 已核验来源」分开上报（Phase 3/4/7）。

### P1

4. Radar 每日采集失败告警与原因区分（Phase 4）。
5. 命名统一：AI 侍酒师 / AI Sommelier（2026-12-24 已闭环）。
6. Astro 7 推送后跑通 CI / Pages（Phase 1）。
7. 模型服务层作为独立里程碑，不与规则引擎混称（Phase 5）。
8. 569 页逐页索引价值复核与薄页 noindex（Phase 7）。

### P2

9. 地图包体与懒加载、图片预算、Lighthouse 基线（Phase 8）。
10. 酒窖导入导出兼容矩阵与 Markdown 报告模板（Phase 6）。
11. 双语术语与同义词扩展（Phase 3）。

### P3

12. 账户 / 云同步 / 商家 SaaS / 交易：仅在真实需求验证与合规评估后立项。

## 12. 建议执行顺序

1. 合并 Astro 7 分支并让 CI / Pages 绿（本审计已完成本地验证）。
2. 许可 + 品牌前置（P0）。
3. 真实内容与来源核验（先 20 个高质量实体，不追求页面数）。
4. Radar 告警 + 人工审核队列。
5. 侍酒师命名统一与模型服务独立立项。
6. 逐页 SEO 复核与性能基线。
