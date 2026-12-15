# 生产部署（A 轮落地，2026-12-15）

## 当前方式：Docker + 零依赖静态服务

```bash
# 1) 构建（SITE_URL 决定 canonical/sitemap，必须与真实访问地址一致）
docker build -t uwine:v0.0.1-a --build-arg SITE_URL=http://111.119.195.51:9989 .

# 2) 运行（9989 端口，重启自动拉起）
docker run -d --name uwine --restart unless-stopped -p 9989:9989 uwine:v0.0.1-a

# 3) 验证
docker ps --filter name=uwine
curl -I http://127.0.0.1:9989/
```

关键文件：`Dockerfile`、`scripts/serve.mjs`（含 MIME、缓存策略、路径穿越防护、404 回退）、`.env.example`。

**当前线上（2026-12-15 切换）**：镜像 `uwine:v0.0.1-b`（Round 04–06 视觉升级：Sunny Token、A 方向 Logo/Favicon、底部导航等；9999 预检实例验证后切换，`http://111.119.195.51:9989` 公网实测 200）。回滚：

```bash
docker stop uwine && docker rm uwine
docker run -d --name uwine --restart unless-stopped -p 9989:9989 uwine:v0.0.1-a
```

注：镜像构建取工作树快照（`apps/site` + `data`）。内容补充进程的后续数据增量在下一次构建部署前不在线上生效。

## 无 Docker 时的等价方式（systemd 示例，仅供采用时改路径）

```ini
[Unit]
Description=uWine static site
After=network.target
[Service]
Type=simple
WorkingDirectory=/opt/uwine
Environment=HOST=0.0.0.0 PORT=9989 UWINE_DIST=/opt/uwine/apps/site/dist
ExecStart=/usr/bin/node scripts/serve.mjs
Restart=unless-stopped
User=www-data
[Install]
WantedBy=multi-user.target
```

## 域名 + HTTPS（正式推广前必做）

绑定域名后：`SITE_URL=https://<domain>` 重新构建镜像，并在域名前加反向代理终止 TLS，例如 Caddy：

```
<domain> {
  reverse_proxy 127.0.0.1:9989
}
```

完成前，canonical 指向当前实际地址（临时为 IP:9989），不要提交搜索引擎收录。

## GitHub 发布（待凭据）

本机无 `gh`/远端凭据，本轮未推送。取得仓库权限后：

```bash
git remote add origin <repo-url>
git push -u origin master --tags
```

推送后逐条确认 CI / Pages / link-check 工作流结果（本轮未验证远端运行）。
