import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  CLUSTER_DEFS,
  SUBCATEGORY_CLUSTERS,
  buildKnowledgeClusters,
  clusterIdFor,
  clusterOfArticle,
  type ClusterArticle,
} from '../src/lib/clusters.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const KNOWLEDGE_DIR = resolve(HERE, '../../../data/seed/knowledge');
const ARTICLES: ClusterArticle[] = readdirSync(KNOWLEDGE_DIR)
  .filter((f) => f.endsWith('.json'))
  .map((f) => {
    const data = JSON.parse(readFileSync(resolve(KNOWLEDGE_DIR, f), 'utf8'));
    return { id: data.id, title_zh: data.title_zh, category: data.category, subcategory: data.subcategory };
  });

describe('cluster taxonomy', () => {
  it('has unique ids and covers both modules', () => {
    assert.equal(new Set(CLUSTER_DEFS.map((c) => c.id)).size, CLUSTER_DEFS.length);
    assert.ok(CLUSTER_DEFS.some((c) => c.category === 'viticulture'));
    assert.ok(CLUSTER_DEFS.some((c) => c.category === 'winemaking'));
  });

  it('maps every real subcategory to a defined cluster', () => {
    const clusterIds = new Set(CLUSTER_DEFS.map((c) => c.id));
    for (const article of ARTICLES) {
      assert.ok(article.subcategory, article.id);
      const mapped = SUBCATEGORY_CLUSTERS[article.subcategory as string];
      assert.ok(mapped, `${article.id} subcategory ${article.subcategory} unmapped`);
      assert.ok(clusterIds.has(mapped), mapped);
    }
  });

  it('falls back by category instead of dropping unknown input', () => {
    assert.equal(clusterIdFor('viticulture', 'brand-new-subcategory'), 'vine-physiology');
    assert.equal(clusterIdFor('winemaking', undefined), 'fermentation');
  });
});

describe('building clusters', () => {
  const clusters = buildKnowledgeClusters(ARTICLES, '/uWine/');

  it('accounts for every article exactly once', () => {
    const ids = clusters.flatMap((c) => c.members.map((m) => m.id));
    assert.equal(ids.length, ARTICLES.length);
    assert.equal(new Set(ids).size, ARTICLES.length);
  });

  it('omits empty clusters and keeps definition order', () => {
    for (const cluster of clusters) assert.ok(cluster.members.length > 0);
    const order = clusters.map((c) => CLUSTER_DEFS.findIndex((d) => d.id === c.id));
    assert.deepEqual(order, [...order].sort((a, b) => a - b));
  });

  it('builds member and hub URLs from the deployed base', () => {
    for (const cluster of clusters) {
      assert.ok(cluster.hubHref.startsWith('/uWine/knowledge/'), cluster.hubHref);
      for (const member of cluster.members) {
        assert.equal(member.href, `/uWine/knowledge/${member.id.toLowerCase()}/`);
      }
    }
  });

  it('finds the cluster of a given article', () => {
    const first = clusters[0].members[0];
    assert.equal(clusterOfArticle(first.id, clusters)?.id, clusters[0].id);
    assert.equal(clusterOfArticle('NOPE-999', clusters), null);
  });

  it('is deterministic', () => {
    const again = buildKnowledgeClusters(ARTICLES, '/uWine/');
    assert.deepEqual(again, clusters);
  });
});
