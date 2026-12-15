# 开发与部署指南

## 环境

- Node ≥ 22.23（Astro 5 要求）、npm ≥ 9.6
- Python ≥ 3.11；管线运行依赖：`pip install pyyaml jsonschema`（仅校验需要，核心逻辑为标准库）

## 本地运行

```bash
# 管线
python3 -m pipelines.cli validate
python3 -m pipelines.cli run --dry-run     # 预览候选信号，不写文件
python3 -m pipelines.cli run               # 写 data/candidates/signals.json + 书签/回执
python3 -m pipelines.cli report --dry-run  # 预览周报
python3 -m pipelines.cli report            # 写 docs/radar/weekly-sample-report.md
python3 -m unittest discover -s tests -v

# 站点
cd apps/site
npm install
npm run dev        # http://localhost:4321
npm run build      # 静态产物 dist/
npm run preview
```

## GitHub Pages（项目站点子路径）

项目站点部署在 `/<repo-name>/` 子路径时，构建前设置：

```bash
SITE_BASE=/uwine npm run build
```

`astro.config.mjs` 读取 `SITE_BASE` 作为 `base`，并由 `site` 环境变量生成绝对 URL
（用于 sitemap/OG）。无 `SITE_BASE` 时默认根路径。不要把任何 API Key 放进前端或构建产物。

## 工作流

| 工作流 | 触发 | 做什么 |
|---|---|---|
| `ci.yml` | push / PR | Python 校验与测试、前端类型检查与构建、链接检查 |
| `pages.yml` | main 推送（CI 通过后手动/自动链路） | 构建并部署 GitHub Pages |
| `radar-collect.yml` | 每周定时 + 手动 | 干跑管线生成候选，校验后以待审 PR 形式提交（不直发） |
| `link-check.yml` | push / PR | 扫描 `dist/` 内链有效性 |

注意：工作流定时任务可能延迟；公开仓库 60 天无活动定时任务会被停用；
用 `GITHUB_TOKEN` 推送的提交不会自动触发 Pages 工作流，合并与部署须走显式链路。

## 数据变更流程

改数据 → `python3 -m pipelines.cli validate` → 跑测试 → 提 PR（附来源与核验状态）→
评审合并 → Pages 自动更新。样例数据保持 `*_example` 与 `pending`，不得冒充真实数据。
