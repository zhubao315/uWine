/**
 * AUTO-GENERATED FILE — DO NOT EDIT MANUALLY
 * 
 * Generated from: docs/product/feature-status.yaml
 * Generated at: 2026-12-21T10:07:31.421875
 * 
 * To update: Modify the YAML file and re-run this script.
 */

export type FeatureStatus = 'completed' | 'in-progress' | 'broken' | 'planned' | 'deprecated' | 'not-planned' | 'local-rules-only' | 'not-configured';

export type ModuleStatus = 'live' | 'partial' | 'placeholder' | 'planned' | 'deprecated';

export interface Feature {
  id: string;
  name: string;
  status: FeatureStatus;
  verified: boolean;
  limitations: string[];
  next_steps: string[];
  resolution_note?: string;
}

export interface Module {
  name: string;
  name_en: string;
  status: ModuleStatus;
  maturity: number;
  description: string;
  features: Feature[];
}

export interface FeatureMatrix {
  version: string;
  last_updated: string;
  modules: Record<string, Module>;
}

export const FEATURE_MATRIX: FeatureMatrix = {
  "version": "1.0",
  "last_updated": "2026-12-21",
  "modules": {
    "knowledge": {
      "name": "知识体系",
      "name_en": "Knowledge",
      "status": "live",
      "maturity": 8.2,
      "description": "结构化的葡萄酒专业知识库，涵盖品种、产区、酿造、历史等六大领域",
      "features": [
        {
          "id": "grape-profiles",
          "name": "葡萄品种档案",
          "status": "completed",
          "verified": true,
          "limitations": [
            "部分品种缺少中英文别名（如 Chardonnay ↔ 霞多丽）",
            "少数冷门品种数据不完整"
          ],
          "next_steps": [
            "扩展同义词词典至 200+ 常见品种",
            "补充勃艮第、波尔多特色品种的详细条目"
          ]
        },
        {
          "id": "region-database",
          "name": "世界产区数据库",
          "status": "completed",
          "verified": true,
          "limitations": [
            "27 个产区缺少颜色/酒体结构数据（如 Muscadet）",
            "部分子产区边界为近似值，非官方 GIS 数据"
          ],
          "next_steps": [
            "从 OIV 和各国行业协会 backfill 缺失数据",
            "标注边界精度等级（official/approximate/indicative）"
          ]
        },
        {
          "id": "viticulture-terroir",
          "name": "葡萄栽培与风土",
          "status": "completed",
          "verified": true,
          "limitations": [
            "内容深度略逊于专业教材",
            "缺少交互式图表演示"
          ],
          "next_steps": [
            "增加有机种植、生物动力法专题",
            "制作气候影响可视化图表"
          ]
        },
        {
          "id": "winemaking-techniques",
          "name": "酿造工艺",
          "status": "completed",
          "verified": true,
          "limitations": [
            "流程图缺失，纯文字描述",
            "发酵化学机制解释不够深入"
          ],
          "next_steps": [
            "添加 SVG 流程图（酒精发酵、苹果酸乳酸发酵）",
            "邀请酿酒师审校专业内容"
          ]
        },
        {
          "id": "wine-history",
          "name": "葡萄酒历史",
          "status": "completed",
          "verified": true,
          "limitations": [
            "部分 pre-1900 年条目缺乏权威来源引用",
            "中国葡萄酒历史覆盖较薄"
          ],
          "next_steps": [
            "为古代历史事件补充考古文献引用",
            "增加中国葡萄酒 5000 年历史专题"
          ]
        },
        {
          "id": "tasting-terminology",
          "name": "品鉴术语表",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无音频发音示范",
            "部分术语翻译存在地区差异未标注",
            "36 条中 16 条为系统内部术语（品鉴框架字段），非外部实证来源"
          ],
          "next_steps": [
            "集成 TTS API 提供标准发音",
            "标注大陆/台湾地区术语差异"
          ]
        }
      ]
    },
    "atlas": {
      "name": "世界产区地图",
      "name_en": "Atlas",
      "status": "live",
      "maturity": 7.5,
      "description": "基于 MapLibre 的交互式葡萄酒地理探索工具，支持国家→产区→酒庄层次浏览",
      "features": [
        {
          "id": "interactive-map",
          "name": "交互地图引擎",
          "status": "completed",
          "verified": true,
          "limitations": [
            "WebGL2 在无头环境不可用（测试受限）",
            "移动端缩放控制体验欠佳"
          ],
          "next_steps": [
            "真机测试 iOS Safari / Android Chrome",
            "优化触摸手势识别"
          ]
        },
        {
          "id": "region-search",
          "name": "产区搜索",
          "status": "completed",
          "verified": true,
          "limitations": [
            "不支持模糊匹配（拼写错误无法找到）",
            "中英文混合搜索效果不稳定"
          ],
          "next_steps": [
            "实现 Levenshtein 距离算法（≤2 容错）",
            "增强分词逻辑处理中英混排"
          ]
        },
        {
          "id": "winery-markers",
          "name": "酒庄标记点",
          "status": "completed",
          "verified": true,
          "limitations": [
            "约 200 家酒庄坐标精度不一",
            "部分坐标为近似中心点，非精确位置"
          ],
          "next_steps": [
            "优先采集官方认证酒庄的 GPS 坐标",
            "在 UI 标注坐标来源和精度等级"
          ]
        },
        {
          "id": "appellation-boundaries",
          "name": "法定产区边界",
          "status": "in-progress",
          "verified": false,
          "limitations": [
            "显示的多边形为示意范围，非官方 GIS 边界",
            "用户可能误认为精确边界"
          ],
          "next_steps": [
            "明确标注'示意范围，仅供参考'",
            "长期目标：接入 OIV 官方边界数据"
          ]
        },
        {
          "id": "mobile-experience",
          "name": "移动端体验",
          "status": "completed",
          "verified": true,
          "limitations": [
            "iOS safe-area padding 未真机验证（与 mobile-bottom-nav 共享限制）",
            "手势操作（滑动切换）未实现，当前依赖按钮导航"
          ],
          "next_steps": [
            "真机测试 iPhone SE / iPhone 14 Pro safe-area",
            "可选：增加滑动手势作为按钮导航的补充"
          ]
        },
        {
          "id": "grape-filter",
          "name": "按葡萄品种筛选",
          "status": "planned",
          "verified": false,
          "limitations": [],
          "next_steps": [
            "设计筛选 UI 组件",
            "建立品种→产区关联索引"
          ]
        }
      ]
    },
    "radar": {
      "name": "行业情报",
      "name_en": "Radar",
      "status": "partial",
      "maturity": 7.2,
      "description": "全球葡萄酒行业信息采集、分级与趋势分析系统",
      "features": [
        {
          "id": "rss-collection",
          "name": "RSS 采集管线",
          "status": "completed",
          "verified": true,
          "limitations": [
            "部分源连续失败无告警机制",
            "采集频率固定为每日一次，无法手动触发单源更新"
          ],
          "next_steps": [
            "添加失败计数器 + Slack/邮件告警（>5 次连续失败）",
            "提供管理员界面手动触发特定源"
          ]
        },
        {
          "id": "source-registry",
          "name": "来源登记表",
          "status": "completed",
          "verified": true,
          "limitations": [
            "权威等级未在 UI 展示给用户",
            "部分媒体来源版权限制不清晰"
          ],
          "next_steps": [
            "在情报卡片显示来源可信度徽章",
            "制定 fair use 引用指南供编辑团队参考"
          ]
        },
        {
          "id": "signal-grading",
          "name": "信号分级 (S1-S4)",
          "status": "completed",
          "verified": true,
          "limitations": [
            "高分可能让用户误解为'已事实核验'",
            "缺少人工复核队列界面"
          ],
          "next_steps": [
            "分离'质量分数'与'核验状态'两个维度",
            "构建编辑审核后台（GitHub Issues 临时方案）"
          ]
        },
        {
          "id": "entity-linking",
          "name": "实体关联",
          "status": "completed",
          "verified": true,
          "limitations": [
            "38 条滚动情报中仅 19 条有实体关联（50% recall）——别名词典覆盖有限",
            "无匹配置信度量化",
            "跨语言别名支持不足（中文新闻为主）"
          ],
          "next_steps": [
            "扩展同义词词典（中英双语）",
            "实现模糊匹配 + 上下文推断",
            "建立低置信度匹配的人工复核流程"
          ],
          "resolution_note": "2026-12-18 R19 关账：country 实体链接补全（36 ID 全解析），雷达三页面统一链接渲染，新增 6 项测试。"
        },
        {
          "id": "trend-analysis",
          "name": "趋势分析",
          "status": "completed",
          "verified": true,
          "limitations": [
            "仅统计数量趋势，无情感分析",
            "7 天/30 天窗口固定，无法自定义"
          ],
          "next_steps": [
            "集成 NLP 情感分析（正面/负面/中性）",
            "允许用户自定义时间窗口"
          ]
        },
        {
          "id": "news-archive-page",
          "name": "资讯归档页",
          "status": "completed",
          "verified": true,
          "limitations": [
            "归档以日期为轴（/radar/history/），非按类别/来源筛选；分页与搜索暂缺"
          ],
          "next_steps": [
            "如条目量增长，考虑按来源/主题聚合视图"
          ],
          "resolution_note": "2026-12-18 核实关账：死链菜单项已从 BaseLayout 移除（代码注释在案）； 归档页 /radar/history/ 真实存在且可用（构建产物 84 个日期页）； dist 全量 grep 确认无裸 /radar/news/ 链接残留。 原「broken」状态为陈旧记录——修复先于本次核实完成。"
        },
        {
          "id": "pages-deployment-trigger",
          "name": "Pages 自动部署触发",
          "status": "completed",
          "verified": true,
          "limitations": [
            "dispatch 使用 GITHUB_TOKEN，受仓库策略约束（当前实测可用）"
          ],
          "next_steps": [
            "若 GitHub token 策略变化，迁移到 PAT 或 GitHub App"
          ],
          "resolution_note": "2026-12-18 核实关账：P0 修复已合入（c9db10d 触发 + aa5a26f 等待逻辑加固）； radar-collect.yml 含显式 workflow_dispatch pages.yml 步骤与完成等待； 2026-12-18 实际运行（fc3e818）步骤级证据：Trigger Pages deployment -> success、 Wait for Pages build completion -> success。原「broken」状态为陈旧记录。"
        }
      ]
    },
    "twelve_variables": {
      "name": "12 变量框架",
      "name_en": "12 Variables Framework",
      "status": "live",
      "maturity": 9.0,
      "description": "独特的葡萄酒认知方法论，将知识转化为可操作的品鉴实践体系",
      "features": [
        {
          "id": "methodology-documentation",
          "name": "方法论文档",
          "status": "completed",
          "verified": true,
          "limitations": [],
          "next_steps": [
            "保持现状，定期审校确保准确性"
          ]
        },
        {
          "id": "variable-definitions",
          "name": "12 变量定义",
          "status": "completed",
          "verified": true,
          "limitations": [
            "**必须严格保持原始顺序和定义，不得修改**"
          ],
          "next_steps": [
            "锁定定义文本，任何变更需经产品委员会审批"
          ]
        },
        {
          "id": "interactive-selector",
          "name": "交互式筛选器",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无法保存/加载预设组合",
            "移动端滑动条体验待优化"
          ],
          "next_steps": [
            "实现书签功能（保存常用筛选条件）",
            "优化触摸交互（增加惯性滚动）"
          ]
        },
        {
          "id": "practical-handbook",
          "name": "实操手册",
          "status": "completed",
          "verified": true,
          "limitations": [
            "缺少视频演示辅助理解",
            "案例数量有限（仅 5-6 个典型示例）"
          ],
          "next_steps": [
            "录制系列教学视频（每个变量 3-5 分钟）",
            "扩充至 20+ 真实品鉴案例"
          ]
        },
        {
          "id": "cross-reference-knowledge",
          "name": "知识交叉引用",
          "status": "completed",
          "verified": true,
          "limitations": [
            "部分链接指向占位页面（尚未创建）",
            "引用关系未量化置信度"
          ],
          "next_steps": [
            "审计所有内部链接，修复断链",
            "为关联关系添加'强相关/弱相关'标识"
          ]
        }
      ]
    },
    "discovery": {
      "name": "品鉴与实践",
      "name_en": "Discovery",
      "status": "live",
      "maturity": 7.8,
      "description": "本地优先的品鉴记录工具 + 规则版 AI 诗酒师推荐引擎",
      "features": [
        {
          "id": "tasting-lab-tool",
          "name": "品鉴实验室工具",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无首次使用引导流程",
            "缺少对照实验设计模板"
          ],
          "next_steps": [
            "构建 onboarding wizard（3-4 步引导）",
            "提供预设模板（温度对比、杯型对比、醒酒前后）"
          ]
        },
        {
          "id": "local-storage",
          "name": "本地存储 (localStorage)",
          "status": "completed",
          "verified": true,
          "limitations": [
            "清除浏览器缓存会导致数据丢失",
            "无自动备份提醒机制"
          ],
          "next_steps": [
            "添加导出提醒 banner（30 天未备份时显示）",
            "考虑 IndexedDB 作为更大容量备选方案"
          ]
        },
        {
          "id": "json-import-export",
          "name": "JSON 导入/导出",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无 CSV 格式选项（不适合 spreadsheet 用户）",
            "导入时无法预览冲突解决策略（合并模式：重复 id 直接跳过）"
          ],
          "next_steps": [
            "添加 CSV 转换器",
            "实现导入前 diff 预览界面"
          ]
        },
        {
          "id": "structured-tasting",
          "name": "结构化品鉴（视觉/香气/口感/余味）",
          "status": "completed",
          "verified": true,
          "limitations": [
            "仅记录个人感知，不做香气识别或评分推断",
            "未填字段显示「未填」，无自动补全"
          ],
          "next_steps": [
            "香气家族词库可扩展为可检索的风味轮"
          ]
        },
        {
          "id": "tasting-report",
          "name": "个人品鉴报告",
          "status": "completed",
          "verified": true,
          "limitations": [
            "仅 Markdown 文本导出，无图表",
            "报告只汇总本机记录，不含任何客观评分"
          ],
          "next_steps": [
            "增加报告模板选择"
          ]
        },
        {
          "id": "preference-profile",
          "name": "个人偏好画像（样本阈值）",
          "status": "completed",
          "verified": true,
          "limitations": [
            "少于 5 条记录时拒绝生成，只显示样本不足提示",
            "仅统计已填结构化字段，不代表客观品质"
          ],
          "next_steps": [
            "允许用户自选阈值并保留默认小样本保护"
          ]
        },
        {
          "id": "comparison-view",
          "name": "对比视图",
          "status": "completed",
          "verified": true,
          "limitations": [
            "仅支持两条记录并排比较",
            "无差异高亮"
          ],
          "next_steps": [
            "支持差异高亮与多条记录"
          ]
        },
        {
          "id": "history-filtering",
          "name": "历史记录筛选",
          "status": "in-progress",
          "verified": false,
          "limitations": [
            "不支持全文搜索笔记内容",
            "筛选条件组合有限（仅日期/评分/酒类）"
          ],
          "next_steps": [
            "集成轻量级全文搜索引擎（Fuse.js）",
            "增加更多筛选维度（产区、品种、年份）"
          ]
        },
        {
          "id": "ai-sommelier-integration",
          "name": "AI 诗酒师集成",
          "status": "local-rules-only",
          "verified": true,
          "limitations": [
            "**当前为本地规则版，未接入大语言模型**",
            "用户可能期待真正的 AI 对话能力",
            "候选库限于品种 + 产区风格，无法推荐具体瓶装酒"
          ],
          "next_steps": [
            "保持 UI 诚实边界：六大能力入口区分已交付规则引擎与规划中模型对话（R28）",
            "Phase 3+ 评估是否接入 LLM API（需后端基础设施）"
          ]
        }
      ]
    },
    "network": {
      "name": "产业合作",
      "name_en": "Network",
      "status": "placeholder",
      "maturity": 4.0,
      "description": "酒庄、商家与专业机构的合作咨询通道（暂无 SaaS 功能）",
      "features": [
        {
          "id": "partnership-inquiry-form",
          "name": "合作咨询表单",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无自动路由到对应团队",
            "提交后无确认邮件/消息通知"
          ],
          "next_steps": [
            "设置 email forwarding rules（按地区/类型分流）",
            "集成表单提交成功后的感谢页面"
          ]
        },
        {
          "id": "business-directory",
          "name": "商业目录",
          "status": "planned",
          "verified": false,
          "limitations": [],
          "next_steps": [
            "定义范围（curated vs. open listing）",
            "设计审核流程确保质量"
          ]
        },
        {
          "id": "saas-features",
          "name": "SaaS 功能",
          "status": "not-planned",
          "verified": false,
          "limitations": [
            "库存管理、POS 集成等复杂度爆炸",
            "维护成本远超当前团队 capacity"
          ],
          "next_steps": [
            "重新评估时机：需在 product-market fit 之后",
            "避免 feature creep 陷阱"
          ]
        },
        {
          "id": "transaction-capability",
          "name": "交易能力",
          "status": "not-planned",
          "verified": false,
          "limitations": [
            "支付、物流、售后复杂度极高",
            "与核心定位（知识 + 情报）不符"
          ],
          "next_steps": [
            "保持边界清晰：不做电商平台"
          ]
        }
      ]
    },
    "cross_search_navigation": {
      "name": "跨模块 · search_navigation",
      "name_en": "search_navigation",
      "status": "live",
      "maturity": 7.0,
      "description": "跨模块共享能力（搜索、导航等），由全站统一维护。",
      "features": [
        {
          "id": "site-wide-search",
          "name": "全站搜索",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无同义词扩展（Chardonnay ≠ 霞多丽）",
            "搜索结果排序算法简单（仅关键词匹配度）"
          ],
          "next_steps": [
            "构建别名词典提升召回率",
            "引入 BM25 或类似相关性排序算法"
          ]
        },
        {
          "id": "search-modal-ux",
          "name": "搜索模态框 UX",
          "status": "completed",
          "verified": true,
          "limitations": [
            "无最近搜索历史追踪",
            "移动端键盘遮挡结果列表"
          ],
          "next_steps": [
            "实现 localStorage 存储最近 5 次搜索",
            "优化移动端布局（sticky header + scrollable results）"
          ]
        },
        {
          "id": "navigation-menu-pc",
          "name": "PC 导航菜单",
          "status": "completed",
          "verified": true,
          "limitations": [
            "移动端 12变量/产业合作入口依赖首页与知识菜单（设计如此）"
          ],
          "next_steps": [
            "真机验证 iOS safe-area",
            "下拉菜单键盘导航实测"
          ]
        },
        {
          "id": "mobile-bottom-nav",
          "name": "移动端底部导航",
          "status": "completed",
          "verified": true,
          "limitations": [
            "iOS safe area padding 未验证（潜在重叠风险）"
          ],
          "next_steps": [
            "真机测试 iPhone SE / iPhone 14 Pro",
            "添加 env(safe-area-inset-bottom) CSS"
          ]
        },
        {
          "id": "breadcrumbs",
          "name": "面包屑导航",
          "status": "completed",
          "verified": true,
          "limitations": [
            "首页与顶级 hub 页无面包屑（设计如此：它们本身就是入口）"
          ],
          "next_steps": [
            "如新增页面类型，沿用「首页 → 模块 → 子页」三层规范"
          ],
          "resolution_note": "2026-12-18 R18 关账：748 页面包屑全部以首页起始，about/docs/me 补漏，标签统一（知识/首页），新增 7 项测试。"
        }
      ]
    },
    "cross_ai_sommelier": {
      "name": "跨模块 · ai_sommelier",
      "name_en": "ai_sommelier",
      "status": "live",
      "maturity": 7.0,
      "description": "跨模块共享能力（搜索、导航等），由全站统一维护。",
      "features": [
        {
          "id": "intent-classification",
          "name": "意图分类",
          "status": "completed",
          "verified": true,
          "limitations": [
            "仅支持中文关键词匹配（英文仅识别 red wine / white wine 颜色词）",
            "多意图时取第一个命中（可能不准确）"
          ],
          "next_steps": [
            "扩展英文关键词支持",
            "实现多意图置信度评分 + 用户澄清提示"
          ]
        },
        {
          "id": "recommendation-engine",
          "name": "推荐引擎",
          "status": "local-rules-only",
          "verified": true,
          "limitations": [
            "**基于结构化数据 + 确定性规则，非 LLM**",
            "候选库限于品种 + 产区风格（247 个候选：108 品种 + 139 产区）",
            "无法推荐具体瓶装酒或实时价格"
          ],
          "next_steps": [
            "Phase 3+ 评估接入授权数据源获取具体酒款信息",
            "扩展具体酒款级数据前不编造价格、年份、评分或奖项"
          ]
        },
        {
          "id": "recommendation-explanation",
          "name": "推荐解释（数据来源/规则/置信度/缺口）",
          "status": "completed",
          "verified": true,
          "limitations": [
            "置信度只表示匹配依据充分度（数据完整度 60% + 已选偏好覆盖 40%），不是品质评分或统计概率",
            "候选缺少字段与未选偏好按中性 0.50 处理，并在缺口字段显式列出"
          ],
          "next_steps": [
            "增加具体酒款级字段后扩展解释维度",
            "收集用户对解释文本可读性的反馈"
          ]
        },
        {
          "id": "six-capability-entries",
          "name": "六大能力入口状态分层",
          "status": "completed",
          "verified": true,
          "limitations": [
            "规划中模型对话、酒标自动识别与云同步当前不可用，仅显示规划说明与未配置状态",
            "已交付能力均为本地规则或浏览器本机存储，无后端"
          ],
          "next_steps": [
            "后端与模型服务配置完成后再交付规划中能力",
            "保持入口状态由 advisor.py 单一来源导出"
          ]
        },
        {
          "id": "food-pairing-advice",
          "name": "餐酒搭配建议",
          "status": "completed",
          "verified": true,
          "limitations": [
            "12 种食物类别可能覆盖不全所有菜系",
            "缺少文化特定搭配（如中餐八大菜系）"
          ],
          "next_steps": [
            "扩展至 30+ 食物类型",
            "增加中餐、日餐、印度菜等特色搭配指南"
          ]
        },
        {
          "id": "serving-guidance",
          "name": "侍酒指导",
          "status": "completed",
          "verified": true,
          "limitations": [
            "不考虑具体瓶中的实际状态",
            "醒酒时间建议偏保守"
          ],
          "next_steps": [
            "添加'检查瓶中状态'交互式提示",
            "提供更激进的醒酒选项（针对年轻单宁重酒款）"
          ]
        },
        {
          "id": "poetry-generation",
          "name": "诗意表达生成",
          "status": "completed",
          "verified": true,
          "limitations": [
            "模板有限，长期使用可能感觉重复",
            "无法生成真正原创的诗句"
          ],
          "next_steps": [
            "扩展 poetic_lines 模板库至 50+",
            "引入随机组合算法增加多样性"
          ]
        },
        {
          "id": "label-interpretation",
          "name": "酒标解读",
          "status": "local-rules-only",
          "verified": true,
          "limitations": [
            "**无 OCR 能力，仅人工核对清单；自动识别属规划中**",
            "三档可信度判断基于规则，非机器学习"
          ],
          "next_steps": [
            "保持 UI 明确说明模型服务未配置与人工核对入口",
            "Phase 3+ 评估集成视觉模型（需后端支持）"
          ]
        },
        {
          "id": "real-llm-chat",
          "name": "真实 LLM 对话",
          "status": "not-configured",
          "verified": false,
          "limitations": [
            "**当前完全未配置，不得假装拥有此功能（规划中 · 模型对话）**",
            "需要后端基础设施 + API 密钥管理",
            "成本控制和日志脱敏机制待设计"
          ],
          "next_steps": [
            "保持诚实边界：UI 显示'未接入大模型'与'规划中 · 模型对话'",
            "Phase 3+ 制定详细的 LLM 集成方案"
          ]
        }
      ]
    }
  }
};

/**
 * Find a feature by its ID across all modules.
 */
export function findFeature(featureId: string): Feature | null {
  for (const module of Object.values(FEATURE_MATRIX.modules)) {
    const feature = module.features.find(f => f.id === featureId);
    if (feature) return feature;
  }
  return null;
}

/**
 * Get all features with a specific status.
 */
export function getFeaturesByStatus(status: FeatureStatus): Feature[] {
  const results: Feature[] = [];
  for (const module of Object.values(FEATURE_MATRIX.modules)) {
    results.push(...module.features.filter(f => f.status === status));
  }
  return results;
}

/**
 * Get human-readable status text in Chinese.
 */
export function getStatusText(status: FeatureStatus): string {
  const statusMap: Record<FeatureStatus, string> = {
    'completed': '已完成',
    'in-progress': '进行中',
    'broken': '存在问题',
    'planned': '规划中',
    'deprecated': '已废弃',
    'not-planned': '暂不计划',
    'local-rules-only': '本地规则版',
    'not-configured': '未配置'
  };
  return statusMap[status] || status;
}

/**
 * Get appropriate icon for status (emoji or SVG path).
 */
export function getStatusIcon(status: FeatureStatus): string {
  const iconMap: Record<FeatureStatus, string> = {
    'completed': '✅',
    'in-progress': '🔄',
    'broken': '❌',
    'planned': '📋',
    'deprecated': '⚠️',
    'not-planned': '🚫',
    'local-rules-only': '🔄',
    'not-configured': '❌'
  };
  return iconMap[status] || '❓';
}

/**
 * Check if a feature is fully operational (completed + verified).
 */
export function isOperational(featureId: string): boolean {
  const feature = findFeature(featureId);
  return feature?.status === 'completed' && feature.verified === true;
}

