#!/usr/bin/env node
/**
 * uWine production static server (zero dependencies, Node >= 18).
 *
 * Serves the Astro build output. Used in production via Docker
 * (see Dockerfile / docs/deployment/PRODUCTION.md); replaces `astro preview`.
 *
 * Env:
 *   HOST        bind address (default 0.0.0.0)
 *   PORT        listen port  (default 9989)
 *   UWINE_DIST  directory to serve (default: apps/site/dist relative to cwd,
 *               or /srv/dist inside the Docker image)
 */
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { extname, join, normalize, resolve, sep } from 'node:path';
import { existsSync } from 'node:fs';

const HOST = process.env.HOST || '0.0.0.0';
const PORT = Number(process.env.PORT || 9989);
const DIST =
  process.env.UWINE_DIST ||
  (existsSync('/srv/dist') ? '/srv/dist' : resolve(process.cwd(), 'apps/site/dist'));

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8',
  '.woff2': 'font/woff2',
};

function cacheControl(urlPath, filePath) {
  if (urlPath.startsWith('/_astro/')) return 'public, max-age=31536000, immutable';
  if (filePath.endsWith('.html')) return 'public, max-age=300, must-revalidate';
  return 'public, max-age=86400';
}

async function resolveFile(urlPath) {
  const clean = normalize(decodeURIComponent(urlPath)).replace(/^(\.\.[/\\])+/, '');
  const base = resolve(DIST, '.' + clean.split('/').join(sep));
  if (!base.startsWith(resolve(DIST))) return null; // path traversal guard
  const candidates = [
    base,
    join(base, 'index.html'),
    base.endsWith('.html') ? base : base + '.html',
  ];
  for (const c of candidates) {
    try {
      const s = await stat(c);
      if (s.isFile()) return c;
    } catch {
      /* try next */
    }
  }
  return null;
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url || '/', 'http://localhost');
    let file = await resolveFile(url.pathname);
    let status = 200;
    if (!file) {
      file = join(DIST, '404.html');
      status = existsSync(file) ? 404 : 404;
    }
    const body = await readFile(file);
    res.writeHead(status, {
      'content-type': MIME[extname(file)] || 'application/octet-stream',
      'cache-control': cacheControl(url.pathname, file),
      'x-content-type-options': 'nosniff',
      'referrer-policy': 'strict-origin-when-cross-origin',
    });
    if (req.method === 'HEAD') return res.end();
    res.end(body);
  } catch (err) {
    res.writeHead(500, { 'content-type': 'text/plain; charset=utf-8' });
    res.end('Internal Server Error');
    console.error(err);
  }
});

server.listen(PORT, HOST, () => {
  console.log(`uWine static server listening on http://${HOST}:${PORT} (dist: ${DIST})`);
});
