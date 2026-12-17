# AI 侍酒师功能规划文档

**版本**: 1.1  
**日期**: 2026-12-17  
**状态**: Phase 1（MVP）已交付 · Phase 2–4 规划中

---

## ✅ v1 交付状态（2026-12-17）

**已上线**：`/sommelier/` 静态页面（无需后端），规则驱动推荐引擎。

| 能力 | 状态 | 说明 |
|---|---|---|
| 结构特征推荐（酒体/单宁/酸度） | ✅ 已交付 | 客户端 React island，镜像 Python 评分规则 |
| 食物搭配匹配 | ✅ 已交付 | 化学原理驱动（单宁-蛋白、酸度-脂肪） |
| 候选库 | ✅ 已交付 | 36 葡萄品种 + 136 产区（从种子数据导出） |
| 产区风格继承 | ✅ 已交付 | 产区结构特征继承自代表品种，不编造价格档 |
| 预设场景 | ✅ 已交付 | 牛排晚餐 / 清爽白葡萄酒 / 轻松小酌 / 宴客红葡萄酒 |
| 评分透明化 | ✅ 已交付 | 可展开的逐维度评分依据（进度条 + 权重） |
| 搜索可发现性 | ✅ 已交付 | 加入静态搜索索引 |
| 品鉴反馈学习 | ⏳ 规划中 | 需账户体系，未启动 |
| 知识问答 / Radar 集成 | ⏳ 规划中 | Phase 3–4 |
| 云同步 / 个人酒窖 | ⏳ 规划中 | 需独立后端 |

**坚守原则**：可解释优于黑箱、不编造价格/评分/品鉴结论、不做健康功效宣称、不放购买链接。

---

## 🎯 功能定位

**AI 侍酒师（AI Sommelier）** 是 uWine 平台的智能葡萄酒推荐与咨询助手，基于现有的知识库（24 章专业内容）、种子数据（葡萄品种、产区、酒庄）和 Wine Radar intelligence 系统，为用户提供个性化的葡萄酒推荐、食物搭配建议和专业知识问答。

---

## 📋 核心功能模块

### Phase 1: 基础推荐引擎（MVP）
**目标**: 基于简单规则的用户偏好匹配

#### 1.1 用户偏好收集
- **口味偏好**: 酒体轻重（轻盈/中等/饱满）、甜度（干型/半干/甜型）、酸度（高/中/低）
- **价格区间**: 入门级（<100）、中端（100-300）、高端（>300）
- **场合**: 日常饮用、商务宴请、礼物、特殊庆祝
- **食物搭配**: 红肉、白肉、海鲜、奶酪、甜点、素食

#### 1.2 推荐算法
```python
def recommend_wines(user_preferences, wine_database):
    """
    基于规则的推荐引擎
    
    Args:
        user_preferences: dict with keys [body, sweetness, acidity, price_range, occasion, food_pairing]
        wine_database: list of wine entities from seed data
    
    Returns:
        ranked list of recommended wines with scores
    """
    # 评分维度
    scores = {
        'body_match': 0.25,      # 酒体匹配度
        'sweetness_match': 0.20, # 甜度匹配度
        'price_fit': 0.20,       # 价格适配度
        'food_pairing': 0.25,    # 食物搭配契合度
        'occasion_suitability': 0.10  # 场合适合度
    }
    
    recommendations = []
    for wine in wine_database:
        score = calculate_composite_score(wine, user_preferences, scores)
        recommendations.append({
            'wine': wine,
            'score': score,
            'reasons': generate_reasons(wine, user_preferences)
        })
    
    return sorted(recommendations, key=lambda x: x['score'], reverse=True)
```

#### 1.3 数据来源
- `data/seed/grapes.json` - 葡萄品种信息（单宁、酸度、酒体特征）
- `data/seed/appellations-*.json` - 产区信息（风格描述、典型酒款）
- `data/seed/wineries.json` - 酒庄数据（如果有）
- `data/seed/knowledge/*.json` - 24 章知识内容（用于解释推荐理由）

---

### Phase 2: 智能对话界面
**目标**: 自然的交互式推荐体验

#### 2.1 对话流程设计
```
用户: "我想找一款适合配牛排的红葡萄酒"

AI 侍酒师: 
"好的！牛排搭配红葡萄酒是关键考虑因素。让我了解几个细节：

1. 您喜欢酒体饱满的还是中等酒体的？
   - 饱满（如赤霞珠、西拉）→ 适合厚重酱汁
   - 中等（如梅洛、桑娇维塞）→ 更 versatile
   
2. 预算范围大概是多少？
   - 入门级（<100 元）
   - 中端（100-300 元）
   - 高端（>300 元）

3. 这是日常晚餐还是特殊场合？"

用户: "中等酒体，200 元左右，日常晚餐"

AI 侍酒师:
"明白了！基于您的偏好，我推荐以下几款：

🍷 **推荐 1: 梅洛（Merlot）**
- 产区: 波尔多右岸（圣埃美隆）或加州纳帕谷
- 特点: 中等酒体，单宁柔和，黑色水果香气
- 推荐理由: 梅洛的单宁不会掩盖牛排的鲜味，果香与烤肉香气完美搭配
- 价格区间: 150-250 元
- [查看专业知识](/knowledge/vt-005) → 葡萄品种章节

🍷 **推荐 2: 桑娇维塞（Sangiovese）**
- 产区: 意大利托斯卡纳（基安蒂）
- 特点: 高酸度，樱桃香气，中等到饱满酒体
- 推荐理由: 意大利传统搭配，酸度解腻，适合意式牛排
- 价格区间: 180-280 元

💡 **侍酒师小贴士**: 
牛排烹饪方式也会影响选择——炭烤适合西拉，煎烤适合梅洛，熟成牛排适合赤霞珠。"
```

#### 2.2 技术实现
- **前端**: React/Vue 组件（或 Astro island）
- **后端**: Python FastAPI/Flask API endpoint
- **对话管理**: 状态机 + 意图识别（简单关键词匹配 → 后续可升级 NLP）
- **知识库集成**: 引用 `data/seed/knowledge/` 中的章节内容

---

### Phase 3: 个性化学习
**目标**: 从用户反馈中持续优化推荐

#### 3.1 反馈机制
- 👍 / 👎 按钮（"这个推荐有帮助吗？"）
- "更多类似推荐" / "换一批" 按钮
- 可选：用户评分（1-5 星）

#### 3.2 学习算法
```python
class PreferenceLearner:
    def __init__(self, user_id):
        self.user_id = user_id
        self.feedback_history = load_feedback(user_id)
    
    def update_preferences(self, wine_id, feedback, rating=None):
        """更新用户偏好模型"""
        if feedback == 'positive':
            # 增加该葡萄酒特征在偏好中的权重
            wine_features = get_wine_features(wine_id)
            self.preference_profile.update_positive(wine_features)
        elif feedback == 'negative':
            # 降低相关特征权重
            wine_features = get_wine_features(wine_id)
            self.preference_profile.update_negative(wine_features)
    
    def get_personalized_weights(self):
        """返回个性化评分权重"""
        return {
            'body_match': self.preference_profile.body_weight,
            'sweetness_match': self.preference_profile.sweetness_weight,
            # ... 动态调整
        }
```

#### 3.3 数据存储
- `data/user_profiles/{user_id}.json` - 用户偏好档案
- `data/feedback_log.jsonl` - 反馈日志（JSONL 格式，便于追加）

---

### Phase 4: 高级功能（未来扩展）
**目标**: 深度整合知识库和外部数据

#### 4.1 知识问答
- "为什么黑皮诺适合配三文鱼？" → 引用 VT-005 葡萄品种章节
- "什么是自然酒？" → 引用 WM-008 特殊工艺章节
- "勃艮第和波尔多有什么区别？" → 引用 WM-012 产区案例章节

#### 4.2  wine radar 集成
- "最近有什么新的葡萄酒新闻？" → 查询 `data/intelligence/latest.json`
- "宁夏产区最近有什么动态？" → 过滤实体标签

#### 4.3 食物搭配图谱
- 构建结构化的食物 - 葡萄酒搭配矩阵
- 基于化学成分（单宁 - 蛋白质、酸度 - 脂肪、甜度 - 辣度）
- 参考知识库中的科学原理章节

---

## 🏗️ 技术架构

### 前端组件
```
apps/site/src/components/sommelier/
├── SommelierChat.astro      # 主对话界面
├── PreferenceForm.astro     # 偏好收集表单
├── WineRecommendation.astro # 推荐结果卡片
├── FeedbackButtons.astro    # 反馈按钮
└── KnowledgeReference.astro # 知识引用链接
```

### 后端 API
```
apps/api/ (新建或扩展现有)
├── routes/
│   └── sommelier.py         # API 路由
├── services/
│   ├── recommendation.py    # 推荐引擎
│   ├── dialogue.py          # 对话管理
│   └── learning.py          # 偏好学习
└── models/
    ├── user_profile.py      # 用户档案模型
    └── wine_entity.py       # 葡萄酒实体模型
```

### 数据层
```
data/
├── seed/                    # 现有种子数据（只读）
│   ├── grapes.json
│   ├── appellations-*.json
│   └── knowledge/*.json
├── user_profiles/           # 新建：用户偏好档案
│   └── {user_id}.json
├── feedback_log.jsonl       # 新建：反馈日志
└── sommelier_config.json    # 新建：推荐算法配置
```

---

## 📊 实施计划（10 轮迭代）

### Iteration 1-2: MVP 基础推荐
- [ ] 设计用户偏好数据结构
- [ ] 实现简单规则推荐引擎
- [ ] 创建基础 UI 组件（表单 + 结果展示）
- [ ] 集成种子数据（grapes, appellations）
- **测试**: 10 个不同偏好组合的推荐准确性

### Iteration 3-4: 对话界面优化
- [ ] 实现多轮对话状态管理
- [ ] 添加意图识别（关键词匹配）
- [ ] 设计友好的错误处理和回退逻辑
- [ ] 集成知识引用链接
- **测试**: 5 个典型对话场景的流畅度

### Iteration 5-6: 反馈与学习
- [ ] 实现反馈收集机制（👍/👎）
- [ ] 构建用户偏好档案存储
- [ ] 实现简单的权重调整算法
- [ ] A/B 测试：有学习 vs 无学习的推荐质量对比
- **测试**: 20 次交互后的推荐改善程度

### Iteration 7-8: 高级功能集成
- [ ] 集成 Wine Radar intelligence（实时新闻）
- [ ] 构建食物搭配图谱（结构化数据）
- [ ] 实现知识问答接口（引用 24 章内容）
- [ ] 性能优化（缓存、懒加载）
- **测试**: 10 个复杂查询的响应时间和准确性

### Iteration 9-10: 打磨与文档
- [ ] UI/UX 细节打磨（动画、响应式、无障碍）
- [ ] 编写完整的用户指南
- [ ] 创建开发者文档（API、算法说明）
- [ ] 最终回归测试（所有功能模块）
- **测试**: 端到端用户旅程测试

---

## 🧪 测试策略

### 单元测试
```python
# tests/test_sommelier.py
def test_recommendation_engine():
    """测试推荐引擎的基本逻辑"""
    preferences = {
        'body': 'medium',
        'sweetness': 'dry',
        'price_range': (100, 300),
        'food_pairing': 'red_meat'
    }
    
    recommendations = recommend_wines(preferences, test_wine_db)
    
    assert len(recommendations) > 0
    assert all(r['score'] > 0 for r in recommendations)
    assert recommendations[0]['score'] >= recommendations[-1]['score']

def test_food_pairing_logic():
    """测试食物搭配逻辑"""
    # 单宁 - 蛋白质匹配
    assert should_pair(tannin='high', food='red_meat') == True
    assert should_pair(tannin='high', food='white_fish') == False
    
    # 酸度 - 脂肪匹配
    assert should_pair(acidity='high', food='fried_food') == True
```

### 集成测试
```python
def test_full_dialogue_flow():
    """测试完整对话流程"""
    session = DialogueSession()
    
    # 用户初始查询
    response1 = session.process("我想找配牛排的红酒")
    assert 'body' in response1.next_questions
    
    # 用户回答
    response2 = session.process("中等酒体，200 元")
    assert len(response2.recommendations) > 0
    
    # 用户反馈
    session.give_feedback(response2.recommendations[0]['wine_id'], 'positive')
    
    # 验证偏好已更新
    profile = load_user_profile(session.user_id)
    assert profile.body_weight > initial_weight
```

### 用户测试（A/B Testing）
- **组 A**: 使用基础推荐引擎
- **组 B**: 使用带学习的个性化推荐
- **指标**: 
  - 点击率（CTR）
  - 反馈率（👍/( 👍+👎)）
  - 会话时长
  - 重复使用率

---

## 📈 成功指标

### MVP 阶段（Iteration 1-4）
- ✅ 推荐准确率 ≥ 70%（用户认为推荐相关）
- ✅ 对话完成率 ≥ 80%（用户完成整个流程）
- ✅ 平均响应时间 < 2 秒

### 学习阶段（Iteration 5-6）
- ✅ 反馈收集率 ≥ 30%
- ✅ 个性化推荐 CTR 提升 ≥ 20%（vs 基础版）
- ✅ 用户满意度评分 ≥ 4.0/5.0

### 完整功能（Iteration 7-10）
- ✅ 知识问答准确率 ≥ 85%
- ✅ Wine Radar 集成查询成功率 ≥ 95%
- ✅ 系统可用性 ≥ 99%
- ✅ 用户留存率（7 天后回访）≥ 40%

---

## 🔗 与现有系统的集成点

### 1. Knowledge Base（知识库）
- **路径**: `data/seed/knowledge/*.json` (24 章)
- **用途**: 
  - 引用专业知识解释推荐理由
  - 知识问答的答案来源
  - "了解更多"链接的目标页面

### 2. Wine Radar Intelligence
- **路径**: `data/intelligence/latest.json`, `graded-latest.json`
- **用途**:
  - 回答"最近有什么新动态"类问题
  - 按产区/品种过滤新闻
  - 将 intelligence 中的实体标签映射到推荐

### 3. Atlas（产区地图）
- **路径**: `apps/site/src/pages/atlas/[id].astro`
- **用途**:
  - 从推荐结果链接到产区详情页
  - 地理偏好分析（"我喜欢法国酒" → 过滤 atlas 数据）

### 4. Discovery（发现页）
- **路径**: `apps/site/src/pages/discovery/index.astro`
- **用途**:
  - 探索模式下的随机推荐
  - "试试这个产区"的交叉推广

---

## 🚀 第一步：立即开始实施

### Task 1: 创建基础数据结构
```bash
# 创建用户档案目录
mkdir -p data/user_profiles
touch data/feedback_log.jsonl
touch data/sommelier_config.json
```

### Task 2: 实现核心推荐引擎
```python
# apps/api/services/recommendation.py (或 pipelines/sommelier/)
def recommend_wines(preferences, wine_db):
    """基础规则推荐"""
    pass
```

### Task 3: 创建前端组件骨架
```astro
---
// apps/site/src/components/sommelier/SommelierChat.astro
---
<div class="sommelier-chat">
  <!-- 对话界面 -->
</div>
```

### Task 4: 编写第一个测试
```python
# tests/test_sommelier_basic.py
def test_basic_recommendation():
    """最简推荐测试"""
    pass
```

---

## 📝 注意事项

1. **数据隐私**: 用户偏好档案需要匿名化处理，不收集 PII（个人身份信息）
2. **透明度**: 明确告知用户推荐算法的工作原理（规则基础 vs AI）
3. **可解释性**: 每个推荐都要说明理由（"因为您喜欢中等酒体..."）
4. **退出机制**: 用户可以随时清除偏好档案，重置为默认状态
5. **性能考虑**: 推荐计算应在 2 秒内完成，复杂查询可异步处理

---

**下一步**: 开始 Iteration 1 的实施工作
