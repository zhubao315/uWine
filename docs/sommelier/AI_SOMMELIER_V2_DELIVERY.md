# AI 侍酒师 v2.0 升级交付报告

**版本**: 2.0  
**日期**: 2026-12-17  
**状态**: Web 产品升级 + 独立 Skill 包已交付  
**原则**: 专业是底座，推荐是核心，诗意是差异化体验 —— *懂酒，更懂生活 / Know Wine. Understand Life.*

---

## 1. 现状审计（v1 → v2）

| 维度 | v1（AI 侍酒师） | v2（AI 侍酒师） |
|---|---|---|
| 定位 | 单一推荐工具 | 核心产品：专业底座 + 可解释推荐 + 有依据的诗意表达 |
| 页面能力 | 偏好表单 + 评分卡片 | 8 个能力模块：推荐 / 餐酒搭配 / 侍酒 / 品鉴 / 诗酒 / 酒窖 / 酒标 / 学院 |
| 餐酒搭配 | 仅 10 个食物标签参与打分 | 12 类食物搭配机制 + 结构匹配判定 + 冲突披露 |
| 侍酒 | 无 | 温度区间、杯型理由、醒酒依据、开瓶后保存；不按年份机械推算醒酒时间 |
| 品鉴 | 无 | 外观 / 香气 / 口感 / 综合四段式框架，本机记录 |
| 诗意表达 | 无 | 每候选从真实属性取词；括号注明「风格化表达，不是对该瓶酒的品鉴结论」 |
| 酒标 | 无 | 明确「模型服务未配置」；人工核对清单 + 已确认 / 高概率 / 待确认三档 |
| 酒窖 | 无 | 本机浏览器记录（localStorage），不云同步、不上传 |
| 知识学院 | 无 | 学习路径 + 能力边界表 + Skill 模块索引 |
| 可复用资产 | 仅 Python 评分引擎 | 独立可安装的 `skills/ai-sommelier/`（14 模块、9 工作流、4 模板、4 示例、82 评测用例） |

**v1 保留并延续的约束**：规则透明、无后端也能用、不编造价格/评分/酒庄历史/品鉴结论、不放购买链接、不做健康功效宣称。v1 的评分权重与「未选维度按中性 0.5 处理」保持不变。

**命名调整**：导航、搜索索引、页面标题、发现页统一由「AI 侍酒师」改为「AI 侍酒师」，路径保持 `/sommelier/`（不破坏旧链接）。旧名仍保留在搜索关键词中。

---

## 2. Skill-first 交付表

先做扎实 Skill，再让 Web 调用同一套能力；规则单一来源，避免网页与 Skill 漂移。

| 交付物 | 路径 | 状态 | 关键数字 |
|---|---|---|---|
| Skill 入口 | `skills/ai-sommelier/SKILL.md` | ✅ | 8,438 字符；含硬规则、模式路由、证据分级 A–F |
| 知识模块 | `skills/ai-sommelier/references/*.md` | ✅ | 14 个模块，约 80,000 字符 |
| 标准工作流 | `skills/ai-sommelier/workflows/*.md` | ✅ | 8 个（推荐 / 搭配 / 侍酒 / 品鉴 / 识别 / 盲品 / 酒单 / 诗酒） |
| 结构化输出模板 | `skills/ai-sommelier/templates/*.yaml` | ✅ | 4 个，YAML 解析校验通过 |
| 示例 | `skills/ai-sommelier/examples/*.md` | ✅ | 4 个（推荐 / 搭配 / 品鉴 / 有依据的诗酒） |
| 评测集 | `skills/ai-sommelier/evals/cases.json` + `rubric.md` | ✅ | 82 条，12 个类别，全部字段填充 |
| Skill 校验器 | `skills/ai-sommelier/scripts/validate_sommelier_skill.py` | ✅ | `--json` 输出 PASS，0 error / 0 warning |
| Skill 说明 | `skills/ai-sommelier/README.md` | ✅ | 安装、结构、证据分级、与 uWine 的对应 |
| 规则引擎 | `pipelines/sommelier/recommendation.py` | ✅ | 评分 + 多样性展开 |
| 咨询层 | `pipelines/sommelier/advisor.py` | ✅ | 侍酒 / 搭配 / 品鉴 / 诗酒 / 路由 / 酒标清单，单一事实来源 |
| 导出 | `pipelines/sommelier/export.py` | ✅ | 生成候选与建议载荷 |
| 候选数据 | `data/seed/sommelier-candidates.json` | ✅ | 172 项（36 葡萄品种 + 136 产区），92 KB |
| 建议载荷 | `data/seed/sommelier-advice.json` | ✅ | v1，128 KB：172 侍酒码 + 172 诗酒 + 12 搭配原则 + 4 品鉴段 + 7 酒标字段 |
| 网页应用 | `apps/site/src/components/SommelierApp.tsx` | ✅ | 8 模式单页岛，替换旧 `SommelierPicker.tsx` |
| 页面 | `apps/site/src/pages/sommelier/index.astro` | ✅ | 新 hero、三支柱、诚实边界、能力说明 |
| 测试 | `tests/test_sommelier*.py` | ✅ | 含 advisor / skill / export / 新增 web 契约测试 |

---

## 3. 八个能力模块（Web）

| 模块 | 用户能做什么 | 数据/规则来源 | 诚实标注 |
|---|---|---|---|
| 推荐 | 按颜色、酒体、单宁、酸度、食物选酒；5 个预设场景 | `recommendation.py` 评分与多样性展开；TS 镜像 | 匹配度只表示与偏好一致，不代表品质或价格 |
| 餐酒搭配 | 12 类食物（含辣、甜点、油烟炸物、野味）；结构与冲突 | `advisor.PAIRING_PRINCIPLES` + `pairing_advice` | 机制解释；候选数据不足时标「数据不足」 |
| 侍酒 | 选品种/产区看温度、杯型、醒酒、开瓶后保存 | `advice.serving` + `serving_text` | 风格级建议；醒酒时间不按年份机械推算 |
| 品鉴 | 四段式 21 个字段 + 自由描述，保存/删除本机笔记 | `advice.tasting_framework` | 个人感知，非客观结论；仅本机存储 |
| 诗酒 | 选候选查看一句话 + 段落 + 取词依据 | `advice.poetry` | 固定附 `poetry_scope_note`；禁空泛套话 |
| 酒窖 | 收藏 / 待开 / 已喝；可从推荐卡片一键加入 | 浏览器 localStorage | 不判断真伪、价格或投资价值；不云同步 |
| 酒标 | 人工核对 7 个字段并标三档可信度；字段说明清单 | `advice.label_checklist` | 明确「模型服务未配置」，不伪造 OCR |
| 学院 | 知识路径、能力边界表、Skill 14 模块索引 | 站内知识路由 + Skill 目录 | 已上线/未配置逐项列明 |

### 统一入口：「问问 AI 侍酒师」

- 顶部输入框示例：`今晚吃牛排，配什么酒？`、`推荐一款清爽的白葡萄酒`、`这瓶酒需要醒多久？`、`给黑皮诺写一段酒评`、`想记录一次品鉴笔记`。
- 路由逻辑完整移植 `advisor.classify_intent`：服务 → 搭配 → 品鉴 → 诗酒 → 酒窖 → 推荐；首个命中类别生效。
- 生成偏好预填（颜色 / 酒体 / 单宁 / 酸度 / 食物），并给出命中关键词、预算/年份缺口提示。
- **固定披露**：`本地关键词解析，未接入大语言模型；结果用于跳转与预填，不构成专业结论。`
- 输入清洗：trim、长度限制、空输入提示；不执行任何 HTML/脚本。

---

## 4. 架构

```text
data/seed/grapes.json + appellations-*.json
        │
        ▼
pipelines/sommelier/recommendation.py      评分 / 多样性（Python 权威）
pipelines/sommelier/advisor.py             咨询规则唯一来源（侍酒 / 搭配 / 品鉴 / 诗酒 / 路由）
pipelines/sommelier/export.py              生成静态 JSON
        │
        ├──► data/seed/sommelier-candidates.json  ──► apps/site/src/lib/data.ts
        └──► data/seed/sommelier-advice.json      ──► getSommelierAdvice()
                                                        │
                                                        ▼
                                        apps/site/src/pages/sommelier/index.astro
                                        └─ SommelierApp.tsx (React island, client:load)
                                             ├─ 推荐 / 搭配 / 侍酒 / 诗酒 / 学院：纯本地确定性规则
                                             ├─ 品鉴 / 酒窖：localStorage（键名带版本）
                                             └─ 酒标：人工核对 + 未配置提示
        │
        └──► skills/ai-sommelier/  同一套原则的智能体可安装包（独立复用）
```

- **无后端依赖**：构建产物为纯静态资源；推荐与咨询在浏览器完成，GitHub Pages 可直接托管。
- **单源规则**：服务建议、搭配机制、品鉴框架、诗酒取词与意图路由只在 `advisor.py` 中维护；Web 端按导出载荷解码，Skill 端按同一原则执行。
- **版本化本地存储**：`uwine:sommelier:tasting:v1`、`uwine:sommelier:cellar:v1`；读取时做结构校验与损坏兜底，写入失败时降级到内存并显式告警。
- **无障碍与安全**：模式切换使用 tablist/tab/tabpanel + aria；状态提示使用 `role="status"` / `role="alert"`；正文文本对比全部满足 WCAG 守卫（`text-ink` 不透明度 ≥ 72%）。

### 后续模型服务层（规划，当前未接入）

- 服务端 provider-agnostic 适配层，密钥只在服务端环境变量，不下发、不写死在前端。
- 未配置时返回明确的未配置状态，页面保留本地规则能力，**不降级为假成功**。
- 酒标 OCR/视觉模型和自由对话只有在该层就绪后才会替换当前的人工清单与本地关键词路由。

---

## 5. 数据契约 / Schema

### 5.1 候选（`sommelier-candidates.json`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` / `name_zh` / `name_en` | string | 稳定标识与显示名 |
| `type` | `grape` \| `appellation` | 品种或产区；产区结构继承自代表品种 |
| `color` | `red` \| `white` \| null | 颜色 |
| `body` | `light` \| `medium` \| `full` \| null | 酒体 |
| `tannin` / `acidity` | `low` \| `medium` \| `high` \| null | 结构强度 |
| `sweetness` | 当前导出均为 `dry` | 甜度；缺失时中性处理 |
| `aroma` | string[] | 香气词，用于展示与诗酒取词 |
| `food_pairings` | string[] | 声明适配的食物标签（12 类） |
| `signature_grapes` | string[] | 产区代表品种；展示品种继承依据 |
| `styles` | string[] | 风格描述 |

### 5.2 建议载荷（`sommelier-advice.json`，`version: 1`）

| 键 | 结构 | 规模 |
|---|---|---|
| `serving_text` | `{glass: {code: "名称|理由"}, decant: {code: "标签|理由"}, after: {code: 文本}, temp_note: {code: 文本}}` | 8 / 5 / 6 / 10 |
| `serving` | `{[cid]: {t: [lo, hi], tc, g, d, s}}` | 172 |
| `poetry` | `{[cid]: {one_line, paragraph[], basis[]}}` | 172 |
| `poetry_scope_note` / `serving_scope_note` | string | 固定附注 |
| `pairing_principles` | `{[foodKey]: {label, wants: {body, tannin, acidity}, why[], avoid, examples[]}}` | 12 |
| `tasting_framework` | `{visual, aroma, palate, conclusion}`，每段含 `label`、`fields[{key, label, options[]}]`、`note` | 4 段 21 字段 |
| `label_checklist` | `[{field, what, caution}]` | 7 |

### 5.3 本机存储（浏览器）

| 键 | 记录结构 |
|---|---|
| `uwine:sommelier:tasting:v1` | `{id, createdAt, wineName, wineMeta, values: {[section.field]: option}, note}[]` |
| `uwine:sommelier:cellar:v1` | `{id, name, vintage, detail, status: 收藏\|待开\|已喝, note, addedAt}[]` |

### 5.4 证据与可信度分级（Skill 与页面一致）

| 级别 | 含义 | 使用约束 |
|---|---|---|
| A | 法规/官方标准/一手技术资料 | 可直接陈述，尽量给来源 |
| B | 权威教材与行业共识 | 可陈述，注明共识性质 |
| C | 主流实践/经验规则 | 用「通常/多数」表述 |
| D | 推断（由结构、产区、工艺推导） | 明确标为推断 |
| E | 未核验线索 | 不得写成事实 |
| F | 演示/占位/待确认 | 页面明确标注，不作为事实 |

酒标三档与证据分级对应：`已确认` → 可直接引用；`高概率` → 推断需复核；`待确认` → 不当作事实。

---

## 6. 规则与“提示词”治理

本项目当前**不调用大语言模型**，因此治理对象不是运行时 prompt，而是写入 Skill 与页面规则中的「指令契约 + 内容约束」：

1. **Skill 即提示词契约**：`SKILL.md` 给出不可违背的硬规则——不编造、不臆测具体年份/价格/评分、不做健康宣称、醒酒不按年份机械推算、不假装读到酒标；所有输出必须区分「观察 / 推断 / 未知」。
2. **风格化表达护栏**：禁用空泛套话清单（含「灵魂、时光、岁月、诗和远方」等），每一句意象必须有 `basis` 指向真实字段；始终附带「风格化表达，不是对该瓶酒的品鉴结论」。
3. **机制优先于口诀**：餐酒搭配必须解释酸↔脂肪、单宁↔蛋白质、甜度↔辣/甜点、咸鲜↔单宁与酸度、烹饪方式与酱汁，不写「红酒配红肉」。
4. **不确定就披露**：候选缺结构数据 → `unknown`；预算/年份 → 明确说明候选库无该数据；模型未配置 → 页面直说「未配置」。
5. **健康与安全**：未成年人请勿饮酒；孕期/备孕/服药/开车谨慎提示与无酒精替代；不提供健康建议，不替代真人侍酒师。
6. **防注水校验**：校验器禁止 `TODO/TBD/FIXME/lorem ipsum/placeholder` 等占位词，校验 14 模块、9 工作流、4 模板可解析、82 评测用例字段齐全。

---

## 7. 测试与验收

| 检查项 | 命令 | 结果 |
|---|---|---|
| 全量 Python 测试 | `python3 -m unittest discover -s tests` | 175 tests OK（其中 sommelier 相关 74） |
| 新增 Web 契约测试 | `python3 -m unittest discover -s tests -p "test_sommelier_web.py"` | 通过（见下） |
| Skill 结构/内容校验 | `python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py --json` | `ok: true`，0 error / 0 warning |
| 类型检查 | `cd apps/site && npx astro check` | 0 errors |
| 静态构建 | `SITE_BASE=/uWine npm run build` | 成功，`/sommelier/index.html` 约 300 KB（含内嵌载荷） |
| 内链检查 | `python3 scripts/check_links.py apps/site/dist` | 23,340 内链，0 断链 |
| WCAG 守卫 | `tests/test_knowledge.py` | 无 `text-ink/<72` 违规 |
| 导出重生成 | `python3 -m pipelines.sommelier.export` | 与仓库内 JSON 一致 |

**验收要点对照**：

- [x] 8 个能力模块在 `/sommelier/` 均可交互到达，tab 语义完整。
- [x] 推荐评分权重保持 30/20/15/10/25，未选维度中性 0.5，评分明细可展开。
- [x] 侍酒建议含温度区间、杯型理由、醒酒依据与开瓶后保存，明确「不按年份机械推算」。
- [x] 餐酒搭配显示原则卡（wants/why/avoid/examples）与逐候选 fit、理由、冲突。
- [x] 诗酒表达只从真实属性取词，带 scope note，无禁用套话。
- [x] 酒标模块显示「模型服务未配置」，无上传、无假 OCR；三档可信度分组预览。
- [x] 品鉴笔记与酒窖仅本机 localStorage，损坏数据可兜底，写入失败显式告警。
- [x] 搜索索引与导航同步为「AI 侍酒师」，旧名称仍在搜索关键词中。
- [x] Skill 独立目录完整，可单独复制安装，README 含安装方式。
- [x] 不编造价格、评分、酒庄历史或品鉴结论；页脚含理性饮酒与替代饮品提示。

---

## 8. 已知边界与后续路线

| 能力 | 现状 | 后续条件 |
|---|---|---|
| 推荐 / 搭配 / 侍酒 / 品鉴框架 / 诗酒 / 学院 | ✅ 本地可用 | 持续补充品种与产区风格数据 |
| 本机酒窖 / 品鉴笔记 | ✅ localStorage | 云同步需账户体系与后端（P2） |
| 「问问侍酒师」 | ✅ 本地关键词路由（已披露） | 接入服务端模型 + 提示词治理后升级为对话（P1） |
| 酒标照片识别 | ❌ 未配置模型 | OCR/视觉模型服务 + 可信度分层回传（P1） |
| 个人口味画像 | ⏳ 规划中 | 在本机记录基础上做可解释的偏好汇总（P2） |
| 价格/年份/评分 | 不做 | 无可靠授权数据源时不引入 |

**外部阻塞（沿用）**：OIV 公顷数源不可用；商标检索需人工通道；无真实设备做屏幕阅读器与移动端实测；Playwright 缓存损坏导致 Atlas 地图无法无头验证。

---

## 9. 维护手册

```bash
# 1) 修改 advisor.py 后重新导出静态载荷
python3 -m pipelines.sommelier.export

# 2) 跑全部测试
python3 -m unittest discover -s tests

# 3) 校验 Skill 包
python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py
python3 -m unittest discover -s tests -p "test_sommelier*.py"

# 4) 类型检查与构建
cd apps/site && npx astro check && SITE_BASE=/uWine npm run build
cd ../.. && python3 scripts/check_links.py apps/site/dist
```

**变更约定**：
- 新增/修改侍酒、搭配、诗酒或路由规则时，先改 `advisor.py` 并补 `tests/test_sommelier_advisor.py`，再导出；不要在 TS 中单独改规则。
- 修改 Skill 内容后必须同步 `evals/cases.json` 与 `evals/rubric.md` 中的计数并跑校验器。
- 本地存储结构变更必须升级键名版本号（`...:v2`）并保留旧版本读取兼容。
- 未来接入模型时，密钥只放服务端环境变量；页面未配置状态下不得静默失败或伪造结果。
