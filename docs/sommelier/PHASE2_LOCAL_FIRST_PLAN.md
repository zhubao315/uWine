# AI 诗酒师第二阶段：本地优先架构实施方案

**版本**: 2.1 (Phase 2 Planning)  
**日期**: 2026-12-17  
**策略**: B. 本地优先 + 可升级架构（推荐）  
**状态**: 规划完成，待实施

---

## 一、需求分析

任务书要求实现三个「尚未开放」模块的完整版本：

1. **用户账户与云同步**
2. **酒款档案库与个人酒窖**
3. **收藏/订阅与社区互动**

### 约束条件

- ✅ 当前 uWine 是纯静态 GitHub Pages 站点，无后端
- ✅ 选择策略 B：本地优先 + 可升级架构
- ✅ 不提前假装可用，云同步功能明示「规划中」
- ✅ 为未来切换 API 层预留清晰接口

---

## 二、技术方案

### 核心原则

1. **Local-first**: 所有数据首先存储在本机浏览器（localStorage/IndexedDB）
2. **Upgrade-ready**: 设计清晰的 CloudSync 接口，未来可无缝切换到后端
3. **Honest UX**: 未配置云同步时明确提示，不伪装已同步
4. **Privacy by default**: 用户数据默认仅存本机，导出/导入需显式操作

### 架构分层

```
┌─────────────────────────────────────────┐
│         Presentation Layer              │
│  (React components, forms, tables)      │
├─────────────────────────────────────────┤
│         Domain Logic Layer              │
│  (UserPreferences, CellarManager,       │
│   TastingHistory, Favorites, Profile)   │
├─────────────────────────────────────────┤
│         Storage Adapter Layer           │
│  ┌──────────────┬──────────────────┐    │
│  │ LocalStorage │ CloudSyncAdapter │    │
│  │  (default)   │  (future stub)   │    │
│  └──────────────┴──────────────────┘    │
├─────────────────────────────────────────┤
│         Data Models & Schemas           │
│  (TypeScript interfaces, validation)    │
└─────────────────────────────────────────┘
```

---

## 三、模块设计

### 模块 1：用户账户与偏好（本地版）

#### 功能范围

- ✅ **本地账户配置**（昵称、邮箱可选、饮酒偏好）
- ✅ **口味画像初始化**（问卷式收集：喜欢的酒体/酸度/单宁/甜度）
- ✅ **隐私设置**（是否允许匿名统计、数据导出格式选择）
- ❌ ~~真实注册登录~~（需后端，标注「规划中」）
- ❌ ~~OAuth 第三方登录~~（需后端）

#### 数据结构

```typescript
interface UserProfile {
  id: string;                    // 本地生成 UUID
  nickname: string;              // 必填
  email?: string;                // 可选，用于导出时标识
  createdAt: string;             // ISO timestamp
  
  preferences: TastePreferences;
  privacy: PrivacySettings;
  
  // Future cloud sync fields (reserved)
  syncEnabled?: boolean;         // default false
  lastSyncAt?: string;
}

interface TastePreferences {
  bodyPreference: 'light' | 'medium' | 'full' | null;
  tanninPreference: 'low' | 'medium' | 'high' | null;
  acidityPreference: 'low' | 'medium' | 'high' | null;
  sweetnessPreference: 'dry' | 'off-dry' | 'sweet' | null;
  
  favoriteGrapes: string[];      // grape IDs
  favoriteRegions: string[];     // appellation IDs
  
  experienceLevel: 'beginner' | 'enthusiast' | 'advanced';
  
  dietaryNotes?: string[];       // e.g., ["vegetarian", "no-red-meat"]
}

interface PrivacySettings {
  allowAnonymousStats: boolean;  // default true
  exportFormat: 'json' | 'csv';
  autoDeleteAfterDays?: number;  // optional TTL
}
```

#### UI 组件

- `UserProfileSetup.tsx` — 首次访问时的引导问卷
- `ProfileSettings.tsx` — 修改偏好、导出/删除数据
- `PrivacyNotice.tsx` — 明示「数据仅存本机，云同步为规划中」

#### 存储键名

```
uwine:profile:v1          → UserProfile
uwine:taste-profile:v1    → TastePreferences (derived from behavior)
```

---

### 模块 2：酒款档案库与个人酒窖（增强版）

#### 功能范围

- ✅ **扩展酒窖字段**：购买日期、价格（用户自填）、储存条件、瓶数、饮用记录
- ✅ **品鉴历史关联**：每条酒窖记录可链接到品鉴笔记
- ✅ **适饮窗口提醒**（基于候选库的结构数据 + 用户输入的陈年潜力）
- ✅ **收藏分类**：自定义标签（如「待宴客」「日常口粮」「礼物」）
- ✅ **导出/导入**：JSON/CSV 格式，便于备份或迁移
- ❌ ~~云端同步~~（标注「规划中」）
- ❌ ~~实时价格查询~~（无可靠数据源）

#### 数据结构增强

```typescript
interface CellarEntryV2 {
  id: string;
  
  // Basic info (existing)
  name: string;                  // 酒名/酒款
  vintage?: string;              // 年份
  
  // Enhanced fields
  producer?: string;             // 酒庄/生产商
  region?: string;               // 产区
  grapes?: string[];             // 葡萄品种（多选）
  
  purchaseInfo?: {
    date?: string;               // 购买日期
    price?: number;              // 价格（用户自填，不验证）
    currency?: 'CNY' | 'USD' | 'EUR';
    merchant?: string;           // 购买渠道
  };
  
  storageInfo?: {
    location?: string;           // 存放位置（如「酒窖」「客厅酒柜」）
    condition?: 'ideal' | 'good' | 'risky';  // 储存条件自评
    quantity: number;            // 瓶数，default 1
  };
  
  drinkingWindow?: {
    startYear?: number;          // 适饮开始年份
    endYear?: number;            // 建议饮用截止年份
    basis?: string;              // 依据说明（如「基于赤霞珠典型陈年潜力」）
  };
  
  status: '收藏' | '待开' | '已喝' | '已送礼';
  
  notes?: string;                // 自由备注
  
  linkedTastingNotes?: string[]; // 关联的品鉴笔记 ID 数组
  
  tags?: string[];               // 自定义标签
  
  addedAt: string;               // ISO timestamp
  updatedAt?: string;
}

interface TastingNoteV2 {
  id: string;
  
  wineName: string;
  wineMeta?: string;             // 产区/年份/品种等补充信息
  
  // Link to cellar entry (optional)
  cellarEntryId?: string;
  
  values: Record<string, string>;  // section.field → option
  note?: string;                 // 综合描述
  
  rating?: number;               // 可选：1-5 星个人评分（非客观品质）
  wouldBuyAgain?: boolean;       // 是否愿意再次购买
  
  createdAt: string;
}
```

#### UI 增强

- `CellarManagerV2.tsx` — 扩展表单（购买信息、储存条件、标签）
- `CellarDetail.tsx` — 详情页含品鉴历史链接、适饮窗口可视化
- `TastingHistoryTimeline.tsx` — 按时间线展示所有品鉴记录
- `ExportImportDialog.tsx` — JSON/CSV 导出导入界面

#### 存储键名

```
uwine:cellar:v2                → CellarEntryV2[]
uwine:tasting-notes:v2         → TastingNoteV2[]
uwine:tags:v1                  → string[] (custom tag list)
```

---

### 模块 3：收藏与订阅（本地版 + 未来接口）

#### 功能范围

- ✅ **收藏夹管理**：创建多个收藏夹（如「勃艮第专列」「意大利入门」）
- ✅ **收藏对象**：葡萄品种、产区、酒窖记录、品鉴笔记
- ✅ **订阅偏好**：选择感兴趣的主题（通过本地配置，不真实推送）
- ✅ **个性化推荐增强**：基于口味画像 + 收藏历史优化推荐排序
- ❌ ~~社区互动~~（评论/点赞/分享需后端）
- ❌ ~~实时通知~~（需推送服务）

#### 数据结构

```typescript
interface Collection {
  id: string;
  name: string;                 // 收藏夹名称
  description?: string;
  
  items: CollectionItem[];
  
  isPublic?: boolean;           // reserved for future social features
  createdAt: string;
  updatedAt: string;
}

type CollectionItem = 
  | { type: 'grape'; grapeId: string }
  | { type: 'appellation'; appellationId: string }
  | { type: 'cellar-entry'; cellarEntryId: string }
  | { type: 'tasting-note'; tastingNoteId: string };

interface SubscriptionPreferences {
  topics: string[];             // e.g., ["burgundy", "natural-wine", "pairing-tips"]
  
  frequency?: 'daily' | 'weekly' | 'monthly';  // reserved
  
  channels?: {
    email?: boolean;            // reserved
    browserNotification?: boolean;  // reserved
  };
}

interface TasteProfileDerived {
  // Derived from user behavior (not explicitly set)
  topGrapes: Array<{ id: string; score: number }>;
  topRegions: Array<{ id: string; score: number }>;
  
  averageRating: number;        // from tasting notes
  preferredBodyDistribution: Record<string, number>;  // light/medium/full counts
  
  lastUpdated: string;
}
```

#### UI 组件

- `CollectionsManager.tsx` — 创建/编辑/删除收藏夹
- `CollectionView.tsx` — 查看收藏夹内容，支持拖拽排序
- `SubscriptionSettings.tsx` — 选择感兴趣的主题（明示「本地配置，不真实推送」）
- `PersonalizedRecommendations.tsx` — 在推荐页顶部显示「根据你的口味画像」

#### 存储键名

```
uwine:collections:v1            → Collection[]
uwine:subscriptions:v1          → SubscriptionPreferences
uwine:taste-profile-derived:v1  → TasteProfileDerived (computed)
```

---

## 四、CloudSync 接口设计（未来扩展点）

虽然当前不实现真实云同步，但预留清晰的接口便于后续切换：

```typescript
// src/lib/cloud-sync.ts

export interface CloudSyncAdapter {
  /**
   * Check if cloud sync is available and configured.
   * Returns false in local-only mode.
   */
  isAvailable(): boolean;
  
  /**
   * Sync local data to cloud.
   * Throws error if not available or conflict detected.
   */
  push(userId: string, data: SyncPayload): Promise<SyncResult>;
  
  /**
   * Pull remote data and merge with local.
   * Strategy: last-write-wins by default, configurable per entity type.
   */
  pull(userId: string): Promise<SyncPayload>;
  
  /**
   * Subscribe to real-time updates (future).
   */
  subscribe?(userId: string, callback: (update: SyncUpdate) => void): Unsubscribe;
}

export interface SyncPayload {
  profile?: UserProfile;
  cellar?: CellarEntryV2[];
  tastingNotes?: TastingNoteV2[];
  collections?: Collection[];
  
  lastModified: Record<string, string>;  // entity type → ISO timestamp
}

export interface SyncResult {
  success: boolean;
  conflicts?: Array<{
    entityType: string;
    entityId: string;
    localVersion: any;
    remoteVersion: any;
  }>;
}

// Local-only implementation (default)
export class LocalStorageAdapter implements CloudSyncAdapter {
  isAvailable() { return false; }
  
  async push(): Promise<SyncResult> {
    throw new Error('Cloud sync not configured. Data stored locally only.');
  }
  
  async pull(): Promise<SyncPayload> {
    throw new Error('Cloud sync not configured.');
  }
}

// Future: implement this when backend is ready
export class ApiCloudSyncAdapter implements CloudSyncAdapter {
  constructor(private baseUrl: string, private apiKey?: string) {}
  
  isAvailable() { return true; }
  
  async push(userId: string, data: SyncPayload): Promise<SyncResult> {
    // POST /api/v1/sync/push
    const res = await fetch(`${this.baseUrl}/sync/push`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.apiKey}`,
      },
      body: JSON.stringify({ userId, data }),
    });
    return res.json();
  }
  
  async pull(userId: string): Promise<SyncPayload> {
    // GET /api/v1/sync/pull?userId=xxx
    const res = await fetch(`${this.baseUrl}/sync/pull?userId=${userId}`, {
      headers: { 'Authorization': `Bearer ${this.apiKey}` },
    });
    return res.json();
  }
}

// Factory
export function createSyncAdapter(): CloudSyncAdapter {
  const apiUrl = import.meta.env.PUBLIC_API_URL;
  
  if (apiUrl) {
    return new ApiCloudSyncAdapter(apiUrl);
  }
  
  return new LocalStorageAdapter();
}
```

---

## 五、实施计划

### Phase 2.1：用户账户与偏好（Week 1-2）

**任务**:
1. 创建 `UserProfileSetup.tsx` 引导问卷组件
2. 实现 `ProfileSettings.tsx` 设置页面
3. 添加 localStorage 持久化逻辑
4. 在 `/sommelier/` 页面顶部添加「我的档案」入口
5. 编写测试覆盖数据验证与边界情况

**验收标准**:
- [ ] 新用户首次访问时看到引导问卷
- [ ] 可修改昵称、偏好、隐私设置
- [ ] 数据正确保存到 localStorage
- [ ] 导出功能生成合法 JSON/CSV

### Phase 2.2：酒窖增强版（Week 3-4）

**任务**:
1. 升级 `CellarEntry` schema 到 V2
2. 扩展 `CellarManager.tsx` 表单字段
3. 实现品鉴历史关联逻辑
4. 添加适饮窗口计算与可视化
5. 实现导出/导入功能（JSON + CSV）

**验收标准**:
- [ ] 酒窖记录含购买信息、储存条件、标签
- [ ] 可从品鉴笔记反向链接到酒窖条目
- [ ] 适饮窗口基于结构数据合理推算
- [ ] 导出数据可被重新导入且无损

### Phase 2.3：收藏与订阅（Week 5-6）

**任务**:
1. 实现 `CollectionsManager.tsx` CRUD 操作
2. 创建 `CollectionView.tsx` 展示界面
3. 添加订阅偏好设置（本地配置）
4. 实现口味画像派生逻辑（从行为数据计算）
5. 在推荐页集成个性化排序

**验收标准**:
- [ ] 可创建多个收藏夹并添加不同类型对象
- [ ] 收藏历史影响推荐排序
- [ ] 订阅设置保存但不真实推送（明示）

### Phase 2.4：CloudSync 接口与文档（Week 7）

**任务**:
1. 实现 `cloud-sync.ts` 接口定义
2. 编写 `LocalStorageAdapter`（默认实现）
3. 预留 `ApiCloudSyncAdapter` 骨架代码
4. 编写架构文档说明未来切换步骤
5. 更新所有相关页面的「云同步」提示文案

**验收标准**:
- [ ] CloudSync 接口清晰可用
- [ ] LocalStorageAdapter 正常工作
- [ ] 文档说明如何切换到真实 API

### Phase 2.5：测试与优化（Week 8）

**任务**:
1. 编写集成测试覆盖跨模块交互
2. 性能优化（大量酒窖记录时的渲染）
3. 无障碍审查（键盘导航、屏幕阅读器）
4. 移动端适配检查
5. 修复发现的 bug

**验收标准**:
- [ ] 所有测试通过
- [ ] Lighthouse 性能评分 ≥ 90
- [ ] WCAG AA 合规
- [ ] 移动端体验流畅

---

## 六、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| localStorage 容量限制（~5-10MB） | 大量数据可能超限 | 实现数据压缩、分页加载、定期清理建议 |
| 浏览器隐私模式导致数据丢失 | 用户误操作后无法恢复 | 显式警告 + 一键导出备份 |
| 多标签页同时写入冲突 | 数据不一致 | 使用 `storage` 事件监听 + 乐观锁 |
| Schema 演进破坏旧数据 | 升级后无法读取 | 版本化键名 + 迁移脚本 |

---

## 七、未来切换路径（当有后端时）

### Step 1：部署后端服务

- 技术栈建议：Node.js/Express 或 Python/FastAPI + PostgreSQL
- API 端点：`/api/v1/auth/*`, `/api/v1/sync/*`, `/api/v1/cellar/*`, etc.
- 数据库 Schema：参照本文档的 TypeScript interfaces

### Step 2：实现认证层

- JWT 或 Session-based auth
- OAuth 集成（Google/GitHub/微信）
- 邮箱验证流程

### Step 3：替换 Storage Adapter

```typescript
// Before (local-only)
const adapter = new LocalStorageAdapter();

// After (cloud-enabled)
const adapter = createSyncAdapter(); // reads PUBLIC_API_URL from env
```

### Step 4：数据迁移脚本

- 将 localStorage 数据批量上传到云端
- 保留本地副本作为备份
- 提供回滚机制

### Step 5：更新 UI 文案

- 移除「云同步为规划中」提示
- 添加「已同步」状态指示器
- 实现冲突解决界面

---

## 八、合规与隐私

### 数据收集原则

1. **最小化**：只收集必要字段（昵称必填，邮箱可选）
2. **透明**：明示所有数据存储位置与用途
3. **可控**：用户可随时导出或删除自己的数据
4. **匿名优先**：默认不收集 PII，统计功能需显式同意

### 年龄验证

- 在引导问卷中添加「确认已成年」复选框
- 文案：「我确认已达到当地法定饮酒年龄」
- 未成年人提示：「未成年人请勿饮酒」+ 无酒精替代建议

### GDPR/CCPA 准备（即使当前无后端）

- 提供数据导出功能（Right to Data Portability）
- 提供删除功能（Right to Erasure）
- 隐私政策页面说明数据处理方式

---

## 九、成功指标

### 功能性指标

- ✅ 90%+ 新用户完成引导问卷
- ✅ 平均每个用户创建 5+ 条酒窖记录
- ✅ 30%+ 用户使用导出功能备份数据
- ✅ 个性化推荐点击率提升 20%+

### 技术指标

- ✅ localStorage 读写错误率 < 0.1%
- ✅ 页面加载时间 < 2s（含数据初始化）
- ✅ 大数据量（100+ 条记录）下渲染流畅

### 用户反馈指标

- ✅ 「数据仅存本机」提示清晰易懂
- ✅ 导出/导入功能直观可用
- ✅ 无因数据丢失导致的负面反馈

---

## 十、总结

本方案采用 **Local-first + Upgrade-ready** 策略，在不依赖后端的前提下实现：

1. ✅ **完整的用户账户与偏好系统**（本地版）
2. ✅ **增强的酒款档案库与个人酒窖**（含品鉴历史关联）
3. ✅ **收藏与订阅功能**（本地配置 + 个性化推荐增强）
4. ✅ **清晰的 CloudSync 接口**（为未来切换预留）

所有功能均遵守诚实原则：未配置云同步时明确提示，不假装已同步；用户数据默认仅存本机，导出/导入需显式操作。

**预计工期**: 8 周（单人全职）或 4-5 周（2 人并行）  
**技术风险**: 低（纯前端实现，无外部依赖）  
**维护成本**: 低（localStorage API 稳定，Schema 版本化管理）

---

**下一步行动**: 
1. 确认本方案后开始 Phase 2.1 实施
2. 每周提交进度报告与 demo
3. Phase 2.4 完成后组织内部评审决定是否继续推进真实后端
