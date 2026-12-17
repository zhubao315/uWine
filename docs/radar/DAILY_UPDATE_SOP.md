# Wine Radar 每日更新标准流程（SOP）

**版本**: 1.0  
**生效日期**: 2026-12-17  
**适用范围**: 所有 Wine Radar intelligence 收集、验证、分级和发布流程

---

## 🎯 核心原则

每次更新必须完整执行以下 **7 个步骤**，缺一不可：

1. ✅ 收集（Collection）
2. ✅ 验证（Verification）
3. ✅ 分级（Grading）
4. ✅ 趋势分析（Trend Analysis）
5. ✅ 增强摘要生成（Enhanced Summary Generation）
6. ✅ 报告生成（Report Generation）
7. ✅ 质量检查（Quality Check）

---

## 📋 标准操作流程

### Step 1: 收集（Collection）

**命令**:
```bash
python3 -m pipelines.cli collect
```

**必须确认**:
- [ ] 所有配置的 RSS 源正常运行（6/6 sources OK）
- [ ] 无持续性失败源（如有失败需记录并报告）
- [ ] 新收集项目数量合理（通常 10-60 个/天）
- [ ] 去重机制正常工作（seen.json 更新）

**输出文件**:
- `data/intelligence/daily/YYYY-MM-DD.json` - 每日归档
- `data/intelligence/latest.json` - 滚动 7 天窗口
- `data/intelligence/seen.json` - 去重状态

---

### Step 2: 验证（Verification）

**自动执行**（集成在 collect 命令中）

**必须确认**:
- [ ] 平均置信度 ≥ 75（当前目标：80+）
- [ ] 标记项目数 = 0（或已人工审查）
- [ ] URL 有效性检查通过
- [ ] 无可疑标题模式（点击诱饵、过多标点等）

**输出文件**:
- `data/intelligence/verification-report.json`

**如果验证失败**:
1. 查看 `flagged_items` 列表
2. 人工审查标记项目
3. 决定是否需要调整验证规则
4. 记录任何误报情况

---

### Step 3: 分级（Grading）

**自动执行**（集成在 collect 命令中）

**必须确认**:
- [ ] 所有项目都有等级（A/B/C/D）和推荐分数
- [ ] 等级分布合理（不应全部为 D，除非实体覆盖确实低）
- [ ] Top 10 推荐列表已生成

**输出文件**:
- `data/intelligence/graded-latest.json` - 完整分级列表
- `data/intelligence/daily-digest.json` - Top 10 推荐 + 统计

**分级权重参考**:
- 来源可信度：35%
- 实体相关性：25%
- 内容丰富度：20%
- 时效性：20%

---

### Step 4: 趋势分析（Trend Analysis）

**自动执行**（集成在 collect 命令中）

**必须确认**:
- [ ] 分析了最近 7 天的数据
- [ ] 识别出新兴话题（如有）
- [ ] 覆盖缺口已记录
- [ ] 建议列表已生成

**输出文件**:
- `data/intelligence/trend-report.json`

**关键洞察提取**:
- 顶级实体（哪些产区/国家被频繁提及？）
- 新兴话题（近期峰值 vs 基线）
- 来源多样性（Shannon 指数）
- 覆盖缺口（哪些主要产区未覆盖？）

---

### Step 5: 增强摘要生成（Enhanced Summary Generation）⭐ **最关键步骤**

**必须确认每个项目的 summary_zh 包含**:

#### 【内容摘要】部分
- [ ] 翻译后的标题（title_zh）
- [ ] 摘要片段（excerpt_zh，如原文有提供）
- [ ] 元数据上下文（发布时间 · 涉及实体）

#### 【uWine 专业分析】部分
- [ ] **来源背景**：出版商的可信度和编辑重点
- [ ] **实体分析**：针对涉及的产区/国家/品种的具体建议
- [ ] **时效性评估**：今日/本周/更早的参考价值判断
- [ ] **内容类型推断**：报告/指南/访谈/etc.

**示例格式**:
```
【内容摘要】据Decanter报道：2026 年新西兰黑皮诺报告
经典新西兰黑皮诺……
（发布时间 2026-12-17 · 涉及 新西兰）


【uWine 专业分析】来源背景：国际权威葡萄酒媒体，以盲品评分和深度产区报道著称。 
涉及国家：新西兰。这可能反映国家级市场趋势或政策变化。 
时效性：今日发布，建议优先关注。 
内容类型：研究报告或数据分析，适合深度阅读。
```

**禁止事项**:
- ❌ 不得出现"待核验线索"、"（待核验）"等标识
- ❌ 不得编造事实或超出原文范围的断言
- ❌ 不得使用模板化填充文字（如"该条目为采集线索"单独成句）

---

### Step 6: 报告生成（Report Generation）

**自动执行**（集成在 collect 命令中）

**必须确认**:
- [ ] Markdown 日报已生成（`docs/radar/daily-YYYY-MM-DD.md`）
- [ ] 周报汇总已更新（`docs/radar/weekly-latest.md`）
- [ ] 报告格式符合模板（无"待核验"标签）

**报告结构检查**:
```markdown
# Wine Radar 每日情报 — YYYY-MM-DD

> Generated: timestamp · 状态：采集线索 · 本报告不构成购买、采购或投资建议。

## 来源状态
- ✅ src-decanter: fetched X, new Y
- ...

## 新条目（N）
### [source-id] Title
- 发布时间: ... · 抓取: ...
- 来源: ... · [原文链接](url)
- 摘要（源提供）: ...
- 关联实体: ...
- 状态: S1 信息动态线索 · item_id: `intel-xxx`
```

---

### Step 7: 质量检查（Quality Check）⭐ **最终把关**

**手动或脚本执行**:
```bash
python3 scripts/radar_status.py
```

**必须确认清单**:

#### 数据完整性
- [ ] 所有 JSON 文件有效（无解析错误）
- [ ] latest.json 包含最近 7 天的项目
- [ ] daily/YYYY-MM-DD.json 存在且非空
- [ ] seen.json 已更新

#### 内容质量
- [ ] 抽查 3-5 个项目的 summary_zh，确认包含【uWine 专业分析】
- [ ] 无"待核验"、"详情请以原文为准"等残留标签
- [ ] 中文翻译流畅（非机器直译痕迹过重）
- [ ] 实体标签准确（无误匹配）

#### 系统健康
- [ ] 所有源正常运行（或失败原因已记录）
- [ ] 平均置信度 ≥ 75
- [ ] 标记项目数 = 0（或已处理）
- [ ] 等级分布合理（非全 D）

#### Git 状态
- [ ] 所有更改已提交
- [ ] 提交信息清晰描述变更内容
- [ ] 已推送到 origin/main
- [ ] CI/CD 工作流通过（如适用）

---

## 🚨 常见问题与处理

### Q1: 某个源持续失败怎么办？

**A**: 
1. 检查 `verification-report.json` 中的错误信息
2. 尝试手动访问 RSS feed URL 确认是否可达
3. 如果源已永久失效，从 `data/sources/registry.yaml` 中移除
4. 寻找替代源并添加
5. 在提交信息中记录变更原因

### Q2: 等级全部为 D 正常吗？

**A**: 
- **短期可能正常**：新收集的发现源（Google News）实体覆盖较低
- **长期不正常**：如果连续多天全 D，需要：
  1. 检查分级权重是否合理
  2. 考虑增加更多高可信度源
  3. 审查实体别名索引是否需要更新

### Q3: 如何确保每次都用增强摘要格式？

**A**: 
- `pipelines/translation.py` 中的 `make_summary()` 函数已固化格式
- 新项目自动使用新格式
- **旧项目需要手动重新生成**（见下方脚本）

**批量重新生成脚本**:
```python
import json
from pathlib import Path
from pipelines.translation import make_summary

latest_path = Path('data/intelligence/latest.json')
data = json.loads(latest_path.read_text(encoding='utf-8'))

for item in data['items']:
    if 'summary_zh' in item:
        del item['summary_zh']
    item['summary_zh'] = make_summary(item)

latest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
```

### Q4: 发现"待核验"标签残留怎么办？

**A**: 
1. 运行清理脚本：
```bash
# 清理 JSON 文件
python3 -c "
import json
from pathlib import Path

for json_file in Path('data/intelligence').glob('*.json'):
    data = json.loads(json_file.read_text(encoding='utf-8'))
    items = data.get('items', []) if isinstance(data, dict) else data
    for item in items:
        if 'summary_zh' in item:
            item['summary_zh'] = (item['summary_zh']
                .replace('，详情请以原文为准（待核验线索）。', '。')
                .replace('，详情请以原文为准（待核验）。', '。')
                .replace('（待核验线索）', '')
                .replace('（待核验）', ''))
    json_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
"

# 清理 Markdown 文件
sed -i 's/状态：采集线索（待核验）/状态：采集线索/g; s/状态: 待核验（S1 信息动态线索）/状态: S1 信息动态线索/g' docs/radar/*.md
```

2. 验证清理结果：
```bash
grep -r "待核验" data/intelligence/ docs/radar/ | wc -l  # 应为 0
```

---

## 📊 质量标准指标

### 优秀（A 级）
- 平均置信度 ≥ 85
- 等级分布：A/B 占 30%+
- 实体覆盖：平均每项目 2+ 实体
- 来源多样性：Shannon 指数 ≥ 0.7

### 良好（B 级）
- 平均置信度 75-84
- 等级分布：B/C 占 60%+
- 实体覆盖：平均每项目 1-2 实体
- 来源多样性：Shannon 指数 0.5-0.7

### 需改进（C 级）
- 平均置信度 60-74
- 等级分布：C/D 占 80%+
- 实体覆盖：平均每项目 < 1 实体
- 来源多样性：Shannon 指数 < 0.5

### 不合格（D 级）
- 平均置信度 < 60
- 大量标记项目未处理
- 多个源持续失败
- **需要立即干预**

---

## 🔄 定期维护任务

### 每日（自动）
- ✅ 运行 collect 命令
- ✅ 检查系统状态脚本
- ✅ 审查标记项目（如有）

### 每周（手动）
- [ ] 审查趋势报告，识别新兴话题
- [ ] 检查覆盖缺口，考虑添加新源
- [ ] 抽查 10 个项目的摘要质量
- [ ] 更新实体别名索引（如需要）

### 每月（手动）
- [ ] 全面审计源健康状态
- [ ] 调整分级权重（基于编辑反馈）
- [ ] 归档旧数据文件（如存储紧张）
- [ ] 性能审查（收集时间、文件大小）

### 每季度（手动）
- [ ] 源代码审查（translation.py, grading.py 等）
- [ ] 测试覆盖率检查
- [ ] 文档更新（本 SOP 文档）
- [ ] 利益相关者反馈收集

---

## 📝 提交信息规范

### 格式
```
<type>(<scope>): <subject>

<body>

<footer>
```

### 类型（type）
- `feat`: 新功能
- `fix`:  bug 修复
- `refactor`: 重构
- `docs`: 文档更新
- `style`: 代码风格（不影响功能）
- `chore`: 构建过程或辅助工具变动

### 作用域（scope）
- `radar`: Wine Radar intelligence 系统
- `knowledge`: 知识库内容
- `site`: 网站前端
- `pipeline`: 数据处理管道

### 示例
```
feat(radar): add enhanced Chinese summaries with uWine analysis

- Added source context for 6 publishers
- Implemented entity-based analysis templates
- Increased summary length limit to 800 chars
- Regenerated 38 existing summaries

Closes #123
```

---

## 🔗 相关文档

- **系统架构**: `docs/radar/SYSTEM_ARCHITECTURE.md`
- **优化总结**: `docs/radar/OPTIMIZATION_SUMMARY_2026-12-17.md`
- **治理规则**: `AGENTS.md` (uLife 知识库操作手册)
- **API 文档**: 见各模块 docstring

---

## ✅ 快速检查清单（打印版）

每次更新前打印此清单，逐项勾选：

```
□ Step 1: 收集完成，所有源正常
□ Step 2: 验证通过，平均置信度 ≥ 75
□ Step 3: 分级完成，等级分布合理
□ Step 4: 趋势分析已生成
□ Step 5: 增强摘要格式正确（抽查 3-5 个）
□ Step 6: Markdown 报告已生成
□ Step 7: 质量检查通过（radar_status.py）
□ Git 提交并推送
□ CI/CD 通过（如适用）
```

---

**文档维护者**: uWine 编辑团队  
**最后更新**: 2026-12-17  
**下次审查**: 2027-03-17（季度审查）
