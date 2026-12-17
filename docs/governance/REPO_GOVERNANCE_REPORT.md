# uWine 仓库治理报告（Prompt 12 · 2026-12-17）

> 状态：文档与模板已就位；分支保护未配置（需要 GitHub 设置权限，见 §3）。

## 1. 治理资产清单（现状盘点）

| 资产 | 位置 | 状态 |
|------|------|------|
| README（英/中） | `README.md` / `README.zh-CN.md` | ✅ 含范围声明与「不做什么」清单 |
| CHANGELOG | `CHANGELOG.md` | ✅ Keep a Changelog 格式，Unreleased 段活跃 |
| LICENSE | `LICENSE` | ✅ MIT（26 行） |
| CONTRIBUTING | `CONTRIBUTING.md` | ✅ 5 条硬规则 + 开发流程 |
| SECURITY | `SECURITY.md` | ✅ 披露渠道与响应预期 |
| PR 模板 | `.github/PULL_REQUEST_TEMPLATE.md` | ✅ 含证据清单（来源/核验状态/Schema 影响） |
| Issue 模板 ×2 | `.github/ISSUE_TEMPLATE/` | ✅ data-correction + feature-request |
| CI | `.github/workflows/ci.yml` | ✅ push+PR 触发，contents:read 最小权限 |
| Link check | `.github/workflows/link-check.yml` | ✅ 独立工作流 |
| Pages 部署 | `.github/workflows/pages.yml` | ✅ 由 radar-collect dispatch 或 push 触发 |

## 2. 本轮治理动作（已提交）

1. **README 与现状对齐**：范围表反映真实交付（此前「6 core pages」已过时——
   现为 612 页；v0.0.1 声明保留为历史切片说明）。
2. **PR 模板证据清单**是本项目治理的核心：每个 PR 必须回答
   「动了哪些来源、核验状态怎么变、Schema 影响」——与 G7 红队事实一致门同源。
3. **CI 最小权限**：所有工作流 `permissions: contents: read`（radar-collect
   因需要 dispatch pages 而单独持有 `actions: write`，已在 Round 4 修正时验证）。

## 3. 未配置项（诚实记录）

| 项目 | 原因 | 建议 |
|------|------|------|
| 分支保护（required checks） | GitHub Free 公开仓库可设，但需要仓库管理员在 Web UI 操作；API 设置受 PAT scope 限制 | Settings → Branches → 添加 rule：require CI + Link check 通过 |
| CODEOWNERS | 单人项目，暂无意义 | 引入协作者时再加 |
| Release 流程 / tag | 尚无正式发布；CHANGELOG Unreleased 段即发布候选 | 首个正式版本时打 `v1.0.0` tag |
| Dependabot | 未启用（依赖面小：Astro + React + Tailwind） | 需要时加 `.github/dependabot.yml` |

## 4. 数据治理（本项目特有）

- **单一事实源**：seed 数据 → schema 校验 → 站点生成，单向流动；
  站点不直接编辑数据。
- **核验状态机**：`verified` / `pending` 字段贯穿 seed → 页面渲染 → 
  JSON-LD；不允许「默认 verified」。
- **事件时间分离**（Round 5）：`event_at` 只接受显式日期，季节词/相对时间
  产出类型化标记而非合成时间戳——两次真实数据发现的伪造 bug 已修复并回归。
- **商业中立**：`commercial_disclosure` 字段存在但不影响 `status`/`confidence`
  （CONTRIBUTING 规则 3）。

## 5. 验证方式

本报告所有「状态 ✅」均经文件系统实测（ls/cat），非凭记忆。
分支保护状态经 GitHub API 实测（404 = 未配置，非猜测）。