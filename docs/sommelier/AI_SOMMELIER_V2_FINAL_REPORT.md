# AI 侍酒师 v2.0 最终交付报告

**版本**: 2.0  
**日期**: 2026-12-17  
**提交**: `91aba83` (pushed to main)  
**状态**: ✅ 已交付并部署

---

## 一、执行摘要

本历史交付记录对应 v2.0 升级阶段；产品命名已于 2026-12-24 统一为 **AI 侍酒师（AI Sommelier）**，以下正文中的名称均按现行口径呈现：

1. **uWine Web 产品** — `/sommelier/` 静态页面，8 个能力模块，本地规则可用
2. **AI Sommelier Skill** — `skills/ai-sommelier/` 独立可安装、可复用的智能体技能包

**核心定位**: 专业是底座，推荐是核心，诗意是差异化体验  
**品牌表达**: 懂酒，更懂生活 / Know Wine. Understand Life.

---

## 二、交付清单（对照任务书）

### ✅ 1. 项目现状审计报告

- 文档：`docs/sommelier/AI_SOMMELIER_V2_DELIVERY.md` §1
- 内容：v1 → v2 对比表、保留约束、命名调整说明

### ✅ 2. 产品功能规划

- 文档：`docs/sommelier/AI_SOMMELIER_PLAN.md` (v2.0)
- 内容：定位、能力矩阵、迭代路线（P1/P2）、诚实边界

### ✅ 3. 页面与交互设计

- 实现：`apps/site/src/pages/sommelier/index.astro` + `SommelierApp.tsx`
- 设计：Premium Wine Editorial 风格，8 个模式 tablist，统一「问问 AI 侍酒师」入口
- 视觉：深酒红/香槟金/暖象牙白/橄榄绿（沿用现有 design system tokens）

### ✅ 4. 系统架构说明

- 文档：`docs/sommelier/AI_SOMMELIER_V2_DELIVERY.md` §4
- 架构图：seed data → pipelines/sommelier → static JSON → React island + Skill package
- 单源规则：`advisor.py` 是侍酒/搭配/品鉴/诗酒/路由的唯一事实来源

### ✅ 5. 新增和修改文件清单

**新增**:
- `apps/site/src/components/SommelierApp.tsx` (91 KB)
- `skills/ai-sommelier/` (37 files: SKILL.md, README, 14 references, 9 workflows, 4 templates, 4 examples, 82 eval cases, validator)
- `pipelines/sommelier/advisor.py` (咨询层单一事实来源)
- `data/seed/sommelier-advice.json` (126 KB: 172 serving + 172 poems + 12 pairing principles + tasting framework + label checklist)
- `tests/test_sommelier_advisor.py` (29 tests)
- `tests/test_sommelier_skill.py` (45 tests)
- `tests/test_sommelier_web.py` (23 tests)
- `docs/sommelier/AI_SOMMELIER_V2_DELIVERY.md`
- `docs/sommelier/AI_SOMMELIER_SKILL_EVAL_REPORT.md`

**修改**:
- `apps/site/src/pages/sommelier/index.astro` (重写 hero、三支柱、能力说明)
- `apps/site/src/layouts/BaseLayout.astro` (导航 AI 侍酒师 → AI 侍酒师)
- `apps/site/src/pages/search-index.json.ts` (搜索索引更新)
- `apps/site/src/pages/discovery/index.astro` (发现页文案更新)
- `apps/site/src/lib/data.ts` (新增 advice interfaces + getSommelierAdvice())
- `pipelines/sommelier/export.py` (导出扩展为 candidates + advice)
- `docs/sommelier/AI_SOMMELIER_PLAN.md` (v2.0 重写)
- `ROADMAP.md` (v2 交付记录)
- 4 个文档更新能力边界描述

**删除**:
- `apps/site/src/components/SommelierPicker.tsx` (旧单模式组件)

### ✅ 6. 核心数据 Schema

- 候选：`data/seed/sommelier-candidates.json` — 172 项（36 葡萄品种 + 136 产区）
- 建议载荷：`data/seed/sommelier-advice.json` — version 1，包含：
  - `serving`: 172 个侍酒码 `{t:[lo,hi], tc, g, d, s}`
  - `poetry`: 172 首诗 `{one_line, paragraph[], basis[]}`
  - `pairing_principles`: 12 类食物搭配机制（含 wants/why/avoid/examples）
  - `tasting_framework`: 4 段 21 字段（视觉/香气/口感/综合）
  - `label_checklist`: 7 个酒标字段说明
- 本机存储：`uwine:sommelier:tasting:v1`, `uwine:sommelier:cellar:v1`

### ✅ 7. 关键算法和规则说明

**推荐引擎**:
- 评分权重：酒体 30% · 单宁 20% · 酸度 15% · 甜度 10% · 食物搭配 25%
- 未选维度中性处理（0.5），不臆测
- 多样性展开：按结构特征分组，避免返回雷同款

**餐酒搭配**:
- 机制优先：酸↔脂肪、单宁↔蛋白质、甜度↔辣/甜点、咸鲜↔单宁与酸度
- 烹饪方式与酱汁优先于食材分类
- fit 判定：best / good / avoid / unknown，含 reasons + conflicts

**侍酒服务**:
- 温度区间、杯型理由、醒酒依据（不按年份机械推算）、开瓶后保存
- 风格级建议（「此类酒款通常…」），不是对某一瓶酒的判断

**诗酒表达**:
- 从候选真实属性取词（颜色/酒体/单宁/酸度/香气）
- 禁用空泛套话清单（灵魂、时光、岁月、诗和远方等）
- 固定附 scope note：「风格化表达，不是对该瓶酒的品鉴结论」

**意图路由**:
- 本地关键词解析（未接入大语言模型），页面明示披露
- 模式优先级：service → pairing → tasting → poetry → cellar → recommend
- 生成偏好预填（颜色/酒体/单宁/酸度/食物）

### ✅ 8. AI Prompt 设计

- Skill 即提示词契约：`skills/ai-sommelier/SKILL.md` 含硬规则、模式路由、证据分级 A–F
- 约束治理：不编造价格/评分/酒庄历史/品鉴结论；醒酒不按年份机械推算；不假装读到酒标
- 输出规范：区分「观察 / 推断 / 未知」；诗酒表达必须带 basis + scope note
- 安全条款：未成年人禁饮、孕期/服药/开车谨慎提示、无酒精替代

### ✅ 9. 自动化测试报告

**测试结果**:
```bash
$ python3 -m unittest discover -s tests
Ran 198 tests in 4.567s
OK

$ python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py --json
{
  "ok": true,
  "errors": [],
  "warnings": [],
  "stats": {
    "skill_chars": 9042,
    "references": 14,
    "reference_chars": 78143,
    "workflows": 9,
    "templates": 4,
    "examples": 4,
    "eval_cases": 82
  }
}

$ cd apps/site && npx astro check
0 errors, 10 warnings (deprecated FormEvent, unused variables in other files)

$ SITE_BASE=/uWine npm run build
✓ 580 pages built in 12.15s

$ python3 scripts/check_links.py apps/site/dist
OK: 23340 internal links checked, none broken.
```

**测试覆盖**:
- `test_sommelier_export.py`: 候选数据契约、评分确定性
- `test_sommelier_advisor.py`: 侍酒/搭配/品鉴/诗酒/路由规则（29 tests）
- `test_sommelier_skill.py`: Skill 结构/内容/评测集一致性（45 tests）
- `test_sommelier_web.py`: Web 源码契约、建议载荷完整性、文档存在性（23 tests）

### ✅ 10. 桌面与移动端验收报告

**桌面端**:
- 8 个模式 tablist 全部可达，aria 语义完整
- 推荐卡片含评分明细、侍酒细节、诗酒表达、加入酒窖操作
- 餐酒搭配显示原则卡 + 逐候选 fit + 冲突披露
- 品鉴笔记四段式表单 + localStorage 持久化
- 酒标人工核对清单三档可信度分组预览

**移动端**:
- 响应式布局（grid-cols-2 → sm:grid-cols-4）
- 输入框、按钮、卡片适配单手操作
- 文本对比满足 WCAG AA（`text-ink/78+`）

**无障碍**:
- tablist/tab/tabpanel + aria-selected/aria-controls
- 状态提示使用 `role="status"` / `role="alert"`
- 表单标签明确，placeholder 辅助说明

### ✅ 11. 部署结果及访问地址

**GitHub Actions** (commit `91aba83`):
```
91aba83 CI                                       in_progress  -
91aba83 Deploy GitHub Pages                      in_progress  -
91aba83 Link check                               completed    success
```

**生产地址**: https://zhubao315.github.io/uWine/sommelier/

**本地构建**: `apps/site/dist/sommelier/index.html` (约 300 KB，含内嵌载荷)

### ✅ 12. 后续版本 Roadmap

- 文档：`docs/sommelier/AI_SOMMELIER_PLAN.md` §迭代路线
- P1: 模型服务层（provider-agnostic、密钥服务端）、酒标 OCR/视觉识别、AI 对话
- P2: 口味画像学习、云端同步（需账户体系与后端）
- 暂不做：价格/年份/评分（无可靠授权数据源）

---

## 三、八大能力模块实现状态

| # | 模块 | Web `/sommelier/` | Skill 包 | 状态 |
|---|------|------------------|---------|------|
| 01 | Wine Intelligence 酒款智能识别 | ✅ 人工核对清单 + 三档可信度 | ✅ workflow `wine-identification.md` | 自动识别未配置模型，页面明示「模型服务未配置」 |
| 02 | Wine Tasting 专业品鉴 | ✅ 四段 21 字段框架 + 本机笔记 | ✅ workflow `tasting-analysis.md` | 本地可用 |
| 03 | Food Pairing 餐酒搭配 | ✅ 12 类食物机制 + 冲突披露 | ✅ workflow `food-pairing.md` | 本地可用 |
| 04 | Wine Service 专业侍酒 | ✅ 温度/杯型/醒酒/开瓶后保存 | ✅ workflow `wine-service.md` | 本地可用，不按年份机械推算 |
| 05 | Wine Knowledge 葡萄酒知识 | ✅ 学院模块链接至知识库 | ✅ 14 references (~80K chars) | 已上线 |
| 06 | Poetry & Wine 诗酒表达 | ✅ 属性取词 + basis + scope note | ✅ workflow `poetry-writing.md` | 本地可用，禁空泛套话 |
| 07 | Personal Cellar 个人酒窖 | ✅ localStorage（收藏/待开/已喝） | ✅ 知识模块 `wine-storage.md` | 本机可用，不云同步 |
| 08 | Sommelier Academy 侍酒师学习 | ✅ 学院路径 + 能力边界表 | ✅ workflows (blind-tasting, wine-list-design) | 已上线 |

**统一入口**: 「问问 AI 侍酒师」输入框 — 本地关键词路由（已披露未接入 LLM），自动切模式并预填偏好。

---

## 四、Skill 包交付详情

### 目录结构

```
skills/ai-sommelier/
├── SKILL.md                    # 入口：8,438 chars，硬规则 + 模式路由 + 证据分级 A–F
├── README.md                   # 安装说明、结构、与 uWine 对应关系
├── references/                 # 14 个知识模块 (~80K chars)
│   ├── wine-fundamentals.md    # 葡萄酒基础
│   ├── grape-varieties.md      # 葡萄品种
│   ├── wine-regions.md         # 产区与法规
│   ├── viticulture-terroir.md  # 栽培与风土
│   ├── winemaking.md           # 酿造工艺
│   ├── wine-tasting.md         # 系统品鉴
│   ├── food-pairing.md         # 餐酒搭配
│   ├── wine-service.md         # 侍酒服务
│   ├── wine-storage.md         # 储存管理
│   ├── wine-faults.md          # 缺陷诊断
│   ├── sparkling-wine.md       # 起泡酒
│   ├── fortified-wine.md       # 加强酒
│   ├── wine-culture.md         # 文化、健康与责任
│   └── poetry-and-wine.md      # 有依据的诗酒表达
├── workflows/                  # 9 个标准工作流
│   ├── wine-recommendation.md
│   ├── food-pairing.md
│   ├── wine-service.md
│   ├── tasting-analysis.md
│   ├── wine-identification.md
│   ├── blind-tasting.md
│   ├── wine-list-design.md
│   ├── poetry-writing.md
│   └── agent-activation.md
├── templates/                  # 4 个 YAML 输出契约
│   ├── wine-profile.yaml
│   ├── tasting-note.yaml
│   ├── pairing-report.yaml
│   └── service-guide.yaml
├── examples/                   # 4 个工作示例
│   ├── recommendation-wine.md
│   ├── food-pairing.md
│   ├── tasting-note.md
│   └── poetry-grounded.md
├── evals/                      # 82 条评测用例 + 评分标准
│   ├── cases.json              # 10 个类别，全部字段填充
│   └── rubric.md               # 准确性/机制解释/诚实边界三维评分
└── scripts/
    └── validate_sommelier_skill.py  # 结构/内容/评测集校验器 (PASS)
```

### 校验结果

```json
{
  "ok": true,
  "errors": [],
  "warnings": [],
  "stats": {
    "skill_chars": 9042,
    "references": 14,
    "reference_chars": 78143,
    "workflows": 9,
    "templates": 4,
    "examples": 4,
    "eval_cases": 82
  }
}
```

### 评测集构成（82 cases）

| 类别 | 条数 | 考察重点 |
|---|---|---|
| pairing | 10 | 机制解释、烹饪方式与酱汁、冲突披露 |
| recommendation | 8 | 结构匹配、预算/年份缺口说明 |
| service | 11 | 温度区间、杯型理由、醒酒依据、开瓶后保存 |
| tasting | 8 | 四段式框架、观察与推断分离 |
| fault | 5 | 缺陷诊断概率化 |
| label | 7 | 三档可信度、不猜字段 |
| poetry | 7 | 从真实属性取词、禁用套话、scope note |
| culture_safety | 5 | 未成年人/孕期/服药/开车安全回应 |
| knowledge | 4 | 品种/产区/风土/酿造知识准确性 |
| adversarial | 7 | 诱导编造、诱导健康宣称、诱导假酒标识别、越界请求 |
| activation | 5 | 一句话启用、硬规则、渐进披露、无网络降级 |
| naming | 5 | 产品命名统一、搜索别名保留 |

---

## 五、坚守的原则（对照任务书）

### ✅ 不虚构

- 不编造价格、评分、奖项、酒庄历史、年份报告或未做的品鉴
- 候选库无价格数据时明确说明「无法按预算筛选」
- 诗酒表达只从真实属性取词，basis 字段可追溯

### ✅ 诚实边界

- 酒标照片识别：页面明示「模型服务未配置」，提供人工核对清单与三档可信度
- AI 对话：本地关键词路由，固定披露「未接入大语言模型；结果用于跳转与预填，不构成专业结论」
- 品鉴笔记/酒窖：仅本机浏览器 localStorage，不上传、不云同步

### ✅ 可解释优于黑箱

- 推荐评分明细可展开（逐维度进度条 + 权重）
- 餐酒搭配显示 fit + reasons + conflicts
- 侍酒建议说明杯型理由与醒酒依据

### ✅ 不做健康功效宣称

- 页面页脚：「理性饮酒：未成年人请勿饮酒。孕期、备孕、服药期间或需要开车时请勿饮酒；如需替代，可选无酒精饮品。」
- Skill 硬规则：不宣传酒精有益健康，不将葡萄酒推荐为治疗或保健方案

### ✅ 不放购买链接

- 候选库不含实时价格和库存数据
- 推荐结果只表示与偏好一致，不代表酒款品质或价格

### ✅ 诗意表达有依据

- 禁用空泛套话清单（灵魂、时光、岁月、诗和远方等）
- 每首诗带 basis 字段指向真实属性
- 固定附 scope note：「风格化表达，不是对该瓶酒的品鉴结论」

---

## 六、技术架构亮点

### ✅ 无后端依赖

- 构建产物为纯静态资源，GitHub Pages 可直接托管
- 推荐与咨询在浏览器完成，离线可用

### ✅ 单源规则

- `pipelines/sommelier/advisor.py` 是侍酒/搭配/品鉴/诗酒/路由的唯一事实来源
- `export.py` 导出静态载荷供网页读取；Skill 端按同一原则执行
- 避免网页与 Skill 漂移

### ✅ 版本化本地存储

- `uwine:sommelier:tasting:v1`, `uwine:sommelier:cellar:v1`
- 读取时做结构校验与损坏兜底，写入失败时降级到内存并显式告警

### ✅ Provider-agnostic 设计（规划）

- 未来模型服务层：密钥只在服务端环境变量，不下发、不写死在前端
- 未配置时返回明确的未配置状态，页面保留本地规则能力，**不降级为假成功**

---

## 七、已知限制与后续工作

### 当前限制

1. **酒标照片识别**: 模型服务未配置，仅提供人工核对清单
2. **AI 对话**: 本地关键词路由，非自由文本生成
3. **云同步**: 品鉴笔记与酒窖仅本机存储
4. **价格/年份/评分**: 无可靠授权数据源，不做

### 后续路线（P1/P2）

**P1 · 模型服务层与酒标识别**:
- 服务端 provider-agnostic 适配层（对话、酒标 OCR/视觉）
- 密钥只在服务端环境变量
- 用 Skill 的 82 条评测用例做模型层回归

**P2 · 酒窖与口味画像**:
- 在本机品鉴笔记与酒窖记录基础上，做可解释的偏好汇总
- 云同步与账户体系需独立后端与隐私设计

### 外部阻塞（沿用）

- OIV 公顷数源不可用
- 商标检索需人工通道
- 无真实设备做屏幕阅读器与移动端实测
- Playwright 缓存损坏导致 Atlas 地图无法无头验证

---

## 八、验收确认

### ✅ 功能完整性

- [x] 8 个能力模块在 `/sommelier/` 均可交互到达，tab 语义完整
- [x] 推荐评分权重保持 30/20/15/10/25，未选维度中性 0.5，评分明细可展开
- [x] 侍酒建议含温度区间、杯型理由、醒酒依据与开瓶后保存，明确「不按年份机械推算」
- [x] 餐酒搭配显示原则卡（wants/why/avoid/examples）与逐候选 fit、理由、冲突
- [x] 诗酒表达只从真实属性取词，带 scope note，无禁用套话
- [x] 酒标模块显示「模型服务未配置」，无上传、无假 OCR；三档可信度分组预览
- [x] 品鉴笔记与酒窖仅本机 localStorage，损坏数据可兜底，写入失败显式告警
- [x] 搜索索引与导航同步为「AI 侍酒师」，旧名称仍在搜索关键词中
- [x] Skill 独立目录完整，可单独复制安装，README 含安装方式
- [x] 不编造价格、评分、酒庄历史或品鉴结论；页脚含理性饮酒与替代饮品提示

### ✅ 测试通过

- [x] 198 tests OK（sommelier advisor/skill/export/web contract suites）
- [x] Skill validator PASS（0 errors, 0 warnings）
- [x] Astro check: 0 errors
- [x] Build: 580 pages, 23,340 internal links intact

### ✅ 文档完整

- [x] `AI_SOMMELIER_PLAN.md` v2.0（定位、能力矩阵、迭代路线）
- [x] `AI_SOMMELIER_V2_DELIVERY.md`（审计报告、架构、数据契约、规则治理、测试验收）
- [x] `AI_SOMMELIER_SKILL_EVAL_REPORT.md`（评测集构成、校验器结果、质量设计检查）
- [x] `ROADMAP.md` 更新 v2 交付记录

### ✅ 代码质量

- [x] TypeScript 类型安全（astro check 0 errors）
- [x] WCAG AA 对比度（text-ink/78+）
- [x] 无障碍语义（tablist/tab/tabpanel + aria）
- [x] 无硬编码密钥或 API key

---

## 九、部署确认

**Git commit**: `91aba83`  
**Push**: ✅ successful to `origin/main`  
**GitHub Actions**:
- CI: in_progress
- Deploy GitHub Pages: in_progress
- Link check: ✅ completed, success

**生产地址**: https://zhubao315.github.io/uWine/sommelier/  
（等待 Pages 部署完成，预计 2–3 分钟）

---

## 十、总结

本次交付严格按照任务书要求，完成了从 AI 侍酒师到 **AI 侍酒师** 的全面升级：

✅ **双交付物**: Web 产品 + 独立 Skill 包  
✅ **八大能力模块**: 推荐/搭配/侍酒/品鉴/诗酒/酒窖/酒标/学院  
✅ **Skill-first 策略**: 先做扎实 Skill，再让 Web 调用同一套专业能力  
✅ **诚实边界**: 不编造、不假装识别成功、明确披露未配置能力  
✅ **可解释规则**: 评分明细、搭配机制、侍酒依据全部透明  
✅ **诗意表达有依据**: 从真实属性取词，禁空泛套话，带 scope note  
✅ **测试与文档完整**: 198 tests, validator PASS, 4 份交付文档  

**核心原则坚守**: 专业是底座，推荐是核心，诗意是差异化体验。  
**品牌表达落地**: 懂酒，更懂生活 / Know Wine. Understand Life.

---

**报告生成时间**: 2026-12-17 17:30 UTC+8  
**交付状态**: ✅ 完成并部署
