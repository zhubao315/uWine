# uWine 下一代升级 · 交付记录（本轮）

- 日期：2026-12-21
- 分支：`astro7-2026-12-21`（基于 `main` @ `4d69ef5`）
- 范围说明：这是 Prompt 4 十阶段中的**第一批可验证交付**，不是全部十阶段。未完成项在 §3 明确列出。

## 1. 已完成

| 阶段 | 交付 | 证据 |
|---|---|---|
| Phase 0 | `docs/audit/UWINE_NEXTGEN_AUDIT.md` | 结构盘点 + 基线实测 + P0–P3 风险 |
| Phase 1 | Astro **5.18.2 → 7.5.2**，`@astrojs/react` 4.4.2 → 7.1.10，移除 `@astrojs/tailwind` 6.0.2（其 peer 只支持 Astro ^3–^5），Tailwind 3 继续走 PostCSS | `docs/development/astro7-migration.md` |
| Phase 1 | 脆弱测试修复：`tests/test_atlas_marker_css.py` 不再依赖压缩 CSS 的属性顺序 | 895 tests OK |
| Phase 1 | 构建默认 `SITE_URL` 不再回退到占位域名 `https://uwine.example` | `apps/site/astro.config.mjs` |
| Phase 9 | `LICENSE` 改为纯 MIT；`NOTICE` 顶部加许可范围表；README 增加 Licensing 小节 | `LICENSE` / `NOTICE` / `README.md` |
| Phase 9 | 商标风险保持显式记录（工作名，CN/EU/US 未清查） | `NOTICE` §5、`ROADMAP.md` |
| 通用 | README 状态块从 874 重新生成为 **895** 项 Python 测试 | `scripts/docs_check.py --write` |

## 2. 验证（本地实测）

```
python3 -m unittest discover -s tests      # Ran 895 tests ... OK
cd apps/site && npm test                   # 169/169
cd apps/site && npm run check              # 0 errors, 0 warnings, 10 hints
SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build
                                          # 569 pages, 13.03s (Astro 5 baseline: 17.26s)
```

静态页面扫描（568 个 index.html）：0 缺 title/description/canonical，0 重复 title/description，0 缺 h1/多 h1，0 缺 JSON-LD，0 薄页（正文 < 400 字符）。

## 3. 未完成（需要下一轮或产品决策）

| 阶段 | 未完成项 | 原因 |
|---|---|---|
| Phase 2 | 六大主入口与中英文命名统一（AI 侍酒师 / AI Sommelier） | 2026-12-24 已统一；保留 URL |
| Phase 3 | 知识工程真实内容（20+ 高质量实体、来源核验） | 需要人工内容与来源审核 |
| Phase 4 | Radar 真实来源接入、S3/S4 质量门槛运行 | 需要来源与人工审核；每日采集失败待排查 |
| Phase 5 | 模型服务层（LLM provider、标签 OCR、对话） | 独立工程与密钥管理，不能与规则引擎混称 |
| Phase 6 | 云同步 / 账户 | 明确的产品边界，需需求验证 |
| Phase 7 | 569 页逐页索引价值复核与薄页 noindex | 需要逐页内容判断 |
| Phase 8 | Lighthouse / 真机 / 读屏 | 本轮无浏览器环境 |
| Phase 10 | 推送后 CI / Pages / 线上抽样 | 本环境无推送凭据 |
| P0 | 商标清查 | 法律事项，需本人执行 |

## 4. 提交（本地工作副本 `uwine-work`）

```
d4c5f43 chore(site): upgrade Astro 5.18.2 → 7.5.2, remove deprecated tailwind integration
1118433 docs(license): pure MIT LICENSE, scoped NOTICE, regenerate STATUS block
09b2be2 docs(audit): uWine next-gen Phase 0 audit
```

回滚：`git checkout main`（或 `git revert` 上述提交）。

## 5. 推送前检查清单

1. 推送分支并在 uWine 的 CI / Pages 上验证（Tailwind 产物、地图、搜索、深色模式）。
2. 确认 GitHub 仓库页的 License 从 `NOASSERTION` 变为 `MIT`。
3. 若 CI 对 README 状态块有校验，确保 895 已提交。
4. 决定是否同时开 Tailwind 4 迁移（独立 PR）。
