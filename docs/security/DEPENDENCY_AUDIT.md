# 依赖审计记录（2026-12-21 · R38）

> 本记录只陈述实际执行过的命令与结果，不替代持续监控。依赖更新由 Dependabot（GitHub Actions / npm / pip，每周）推动。

## 站点依赖（apps/site）

```bash
npm audit --omit=dev --audit-level=high --registry=https://registry.npmjs.org
```

结果：**9 个漏洞**（2 low · 3 moderate · 3 high · 1 critical），全部来自构建工具链的传递依赖（Astro → zod / zod-to-ts 等），不是站点运行时自行编写的代码。

- 修复建议：`npm audit fix --force` 会安装 **astro@7.5.2**（跨大版本破坏性升级）。
- 本轮决定：**不做强制大版本升级**。理由是本站为纯静态输出，漏洞位于构建期依赖；贸然跨大版本会破坏已验证的 569 页构建与全部测试。
- 跟踪方式：Dependabot 每周检查；Astro 5.x 若回填修复会自动提 PR；下一次大版本升级单独开轮次评估。
- 本地 npm 镜像（registry.npmmirror.com）不实现 audit 接口，必须显式 `--registry=https://registry.npmjs.org` 才能得到上述结果。

## Python 依赖

- 开发/验证依赖固定在 `requirements-dev.txt`：`PyYAML>=6.0,<7`、`jsonschema>=4.0,<5`。
- 本环境未安装 `pip-audit`，因此未执行 Python 漏洞扫描；CI 使用 GitHub 托管的 Python 3.11 与上述范围版本。该缺口如实记录，不声称已审计。

## 其它加固（同轮）

- 全部工作流统一 Node 24、Python 3.11，并加 `timeout-minutes` 与 `concurrency`。
- 只读工作流的 checkout 设置 `persist-credentials: false`。
- Pages 部署权限收窄到 deploy job（`pages: write`、`id-token: write`）。
- Radar 采集改用 `gh workflow run` 替代第三方 dispatch action。
- CI 新增 `scripts/security_scan.py --check`（凭据形状扫描，命中即失败）。
