# uWine 无障碍报告（Prompt 10 · 2026-12-17）

> 状态：**静态审查完成，真机/读屏实测待做**。本报告区分「已验证」与「待实测」，
> 不把源码推断说成辅助技术实测结果。

## 1. 已验证（静态 + 构建产物）

### 1.1 结构与语义

| 项目 | 状态 | 证据 |
|------|------|------|
| 跳转链接 | ✅ | `BaseLayout.astro:75-79`，`sr-only focus:not-sr-only` → `#main-content` |
| `<html lang>` | ✅ | 613 个构建页全部含 lang |
| 单一 `<h1>`/页 | ✅ | 抽样检查通过 |
| `<main>` 可聚焦 | ✅ | `tabindex="-1"` + `outline-none`（焦点样式由浏览器默认提供） |
| 图片 alt | ✅ | 0 缺失；装饰图用 `alt="" aria-hidden="true"` |

### 1.2 ARIA

| 项目 | 状态 |
|------|------|
| 导航 `aria-current="page"` | ✅ 按激活路由输出 |
| 下拉 `aria-expanded` | ✅ 存在 |
| 搜索对话框 `role="combobox"/"listbox"/"option"` | ✅ SiteSearch 实现 |
| 状态提示 `role="status"/"alert"` | ✅ UserProfileSetup、TastingLab 使用 |

### 1.3 对比度（WCAG 2.1 AA）

冷色 palette 迁移后全部重算（见 FRONTEND_QUALITY_REPORT §1.3）。
源码级强制：`text-ink/NN` 的 NN ≥ 72 由测试把关，本轮真实拦截过违规。

### 1.4 表单与交互组件

| 组件 | 状态 |
|------|------|
| UserProfileSetup | ✅ 按钮用 `aria-pressed`，错误用 `role="alert"`，进度条 `aria-hidden`（数字标签承载真实状态） |
| 年龄门槛 | ✅ 文案明确「自我声明，不做身份核验」——不误导为已验证身份 |
| 搜索模态 | ✅ `<dialog>` + Esc 关闭 + 方向键导航 |

## 2. 待实测（阻塞原因明确）

| 项目 | 阻塞 | 优先级 |
|------|------|--------|
| NVDA/VoiceOver 走查 | 无读屏环境 | P1 |
| 键盘焦点顺序可见性 | 无浏览器截图能力 | P1 |
| iOS VoiceOver + safe-area | 无 iOS 设备 | P1 |
| 放大 200% 布局回流 | 无浏览器 | P2 |
| 减少动态偏好（prefers-reduced-motion） | 未审计 | P2 |

## 3. 已知限制（诚实披露）

1. **地图不可键盘操作**：AtlasMap 为 MapLibre canvas，标记点非 DOM 元素。
   列表回退模式存在，但「地图等价操作」未实现。这是行业普遍限制，
   当前以列表模式作为无障碍路径。
2. **下拉菜单依赖 hover/focus-within**：触屏设备无 hover，依赖点击展开；
   `group-focus-within` 覆盖键盘，但触屏长按行为未实测。
3. **颜色不是唯一信息载体**：状态徽章同时含文字（已核验/待核验等），
   符合 1.4.1；但未做色盲模拟验证。

## 4. 建议的下一步（需要资源）

1. 修复 Playwright 缓存后，跑多视口 + 高对比模式截图回归。
2. 借一台 iOS 真机走查底栏 safe-area 与 VoiceOver。
3. 为 AtlasMap 增加「列表模式」默认开关的 A/B 可用性测试（真实用户）。
