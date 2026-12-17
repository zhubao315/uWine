# AI 诗酒师（AI Sommelier）产品规划与交付状态

**版本**: 2.0  
**日期**: 2026-12-17  
**状态**: 核心产品升级已交付（Web 本地规则版 + 独立 Skill 包）  
**详细交付报告**: [`AI_SOMMELIER_V2_DELIVERY.md`](./AI_SOMMELIER_V2_DELIVERY.md) · **Skill 评测**: [`AI_SOMMELIER_SKILL_EVAL_REPORT.md`](./AI_SOMMELIER_SKILL_EVAL_REPORT.md)

---

## 定位

**AI 诗酒师**是 uWine 的核心产品——专业侍酒师、智能选酒顾问与有依据的诗意表达。

- **专业是底座**：品种、产区、风土、酿造、品鉴、餐酒搭配、侍酒、储存、缺陷、起泡、加强酒、文化责任与诗酒表达（14 个知识模块）。
- **推荐是核心**：按颜色、酒体、单宁、酸度、甜度与食物搭配做可解释的结构匹配。
- **诗意是差异化体验**：每一句意象从候选真实属性取词，固定标注「风格化表达，不是对该瓶酒的品鉴结论」。
- 品牌语：**懂酒，更懂生活 / Know Wine. Understand Life.**

**不做什么**：不编造价格、评分、奖项、酒庄历史、年份报告或未做的品鉴；不做健康功效宣称；不放购买链接；不把个人口味包装为客观品质结论；不代替真人侍酒师对具体酒款与储存状态的判断。

---

## 交付状态（2026-12-17）

### 双交付物

1. **uWine 网页产品** — `/sommelier/`，静态页面（React island `client:load`），无后端
2. **AI 诗酒师 Skill** — `skills/ai-sommelier/`，独立可安装、可复用的智能体技能包

### 能力矩阵

| 能力模块 | Web `/sommelier/` | Skill 包 | 状态 |
|---|---|---|---|
| 推荐（8 项打分 + 多样性展开） | ✅ | ✅ workflow `wine-recommendation.md` | 本地可用 |
| 餐酒搭配（12 类食物机制 + 冲突） | ✅ | ✅ workflow `food-pairing.md` | 本地可用 |
| 侍酒（温度/杯型/醒酒/开瓶后） | ✅ | ✅ workflow `wine-service.md` | 本地可用 |
| 品鉴（四段 21 字段框架） | ✅ 本机笔记 | ✅ workflow `tasting-analysis.md` | 本地可用 |
| 诗酒表达（属性取词 + 依据） | ✅ | ✅ workflow `poetry-writing.md` | 本地可用 |
| 酒窖（收藏/待开/已喝） | ✅ localStorage | ✅ 知识模块 `wine-storage.md` | 本机可用，不云同步 |
| 酒标核对（三档可信度） | ✅ 人工清单 | ✅ workflow `wine-identification.md` | 自动识别未配置模型 |
| 学院（学习路径 + 边界） | ✅ | ✅ 14 references | 已上线 |
| 「问问诗酒师」 | ✅ 本地关键词路由（已披露） | — | 未接入大语言模型 |
| 盲品 / 酒单设计 | — | ✅ workflows | Skill 可用 |

### Skill 规模

- `SKILL.md`：8,438 字符，含硬规则、模式路由、证据分级 A–F
- 14 个知识模块（约 80,000 字符）
- 8 个工作流、4 个 YAML 输出模板、4 个示例
- 62 条评测用例（10 类）+ `rubric.md`
- 校验器：`scripts/validate_sommelier_skill.py`（PASS，0 error / 0 warning）

### 数据与规则

- 候选：172 项（36 葡萄品种 + 136 产区），产区结构继承自代表品种，不编造价格档位。
- 评分权重：酒体 30% · 单宁 20% · 酸度 15% · 甜度 10% · 食物搭配 25%；未选维度中性 0.5。
- 咨询层 `pipelines/sommelier/advisor.py` 是侍酒、搭配、品鉴、诗酒与意图路由的单一事实来源；`export.py` 导出静态载荷供网页读取。
- 后续模型服务层为 provider-agnostic 设计：密钥只在服务端，未配置时明确展示未配置状态，不伪造成功。

### 诚实边界

| 能力 | 当前状态 |
|---|---|
| 推荐 / 搭配 / 侍酒 / 品鉴框架 / 诗酒 / 学院 | ✅ 本地确定性规则，离线可用 |
| 品鉴笔记 / 酒窖 | ✅ 仅本机浏览器 localStorage，不上传、不云同步 |
| 自然语言对话 | ⚠️ 本地关键词解析，页面明示「未接入大语言模型」 |
| 酒标照片识别（OCR / 视觉模型） | ❌ 模型服务未配置；仅人工核对清单与三档记录 |
| 价格 / 年份 / 评分 | 不做（无可靠授权数据源） |
| 云同步 / 账户 | ⏳ 规划中（需独立后端） |
| 口味画像学习 | ⏳ 规划中（P2，在本机记录基础上做可解释汇总） |

---

## 迭代路线（后续）

### P1 · 模型服务层与酒标识别（规划）

- 服务端 provider-agnostic 适配层（对话、酒标 OCR/视觉），密钥只在服务端环境变量。
- 未配置时保持明确的未配置状态；配置后以「已确认 / 高概率 / 待确认」三档回传。
- 用 Skill 的 62 条评测用例做模型层回归；安全与对抗用例失败即阻断。

### P2 · 酒窖与口味画像（规划）

- 在本机品鉴笔记与酒窖记录基础上，做可解释的偏好汇总（用户可查看、可清除）。
- 云同步与账户体系需独立后端与隐私设计，不默认上传。

### 暂不做 / 外部阻塞

- 商标检索（CN / EU / US，类别 9/35/41/42，必要时 +33）需人工通道。
- OIV 公顷数等外部数据源不可用时不补造数字。
- 真实设备屏幕阅读器与移动端实测待具备设备后补做。

---

## 维护

```bash
python3 -m pipelines.sommelier.export
python3 -m unittest discover -s tests
python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py
cd apps/site && npx astro check && SITE_BASE=/uWine npm run build
cd ../.. && python3 scripts/check_links.py apps/site/dist
```

规则改动先改 `advisor.py` / `recommendation.py` 与测试，再导出；不要只在 TypeScript 中修改规则。Skill 内容改动同步评测计数并跑校验器。
