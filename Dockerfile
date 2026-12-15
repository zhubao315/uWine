# uWine production image: build Astro site, serve with zero-dep static server.
# Build:
#   docker build -t uwine:v0.0.1-a --build-arg SITE_URL=https://your-domain.example .
# Run:
#   docker run -d --name uwine --restart unless-stopped -p 9989:9989 uwine:v0.0.1-a

FROM node:22-alpine AS build
WORKDIR /repo
COPY apps/site ./apps/site
COPY data ./data
ARG SITE_URL=https://uwine.example
ARG SITE_BASE=/
ENV SITE_URL=${SITE_URL} SITE_BASE=${SITE_BASE}
RUN cd apps/site && npm ci && npm run build

FROM node:22-alpine AS serve
WORKDIR /srv
COPY scripts/serve.mjs ./serve.mjs
COPY --from=build /repo/apps/site/dist ./dist
ENV UWINE_DIST=/srv/dist HOST=0.0.0.0 PORT=9989
EXPOSE 9989
USER node
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:9989/ || exit 1
CMD ["node", "serve.mjs"]
