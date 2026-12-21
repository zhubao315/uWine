/**
 * Knowledge topic clusters (R40).
 *
 * Maps each article's subcategory onto a named cluster so readers can move
 * from one article to its siblings and back to the module hub. Grouping is
 * editorial taxonomy, not a claim about content similarity: unmapped
 * subcategories fall back to their category cluster instead of disappearing.
 */

export interface ClusterArticle {
  id: string;
  title_zh: string;
  category: string;
  subcategory?: string;
}

export interface ClusterDef {
  id: string;
  label: string;
  description: string;
  category: 'viticulture' | 'winemaking';
}

export interface TopicCluster extends ClusterDef {
  hubHref: string;
  members: Array<{ id: string; title: string; href: string }>;
}

export const CLUSTER_DEFS: ClusterDef[] = [
  { id: 'vine-physiology', label: '葡萄藤与栽培', description: '生理、建园与日常栽培管理。', category: 'viticulture' },
  { id: 'terroir-climate', label: '风土与气候', description: '土壤、地形、气候与案例。', category: 'viticulture' },
  { id: 'vine-health', label: '健康与可持续', description: '病虫害综合防治与可持续实践。', category: 'viticulture' },
  { id: 'ripening-harvest', label: '成熟与采收', description: '成熟度判断与采收决策。', category: 'viticulture' },
  { id: 'human-factors', label: '人与决策', description: '人的判断如何进入葡萄园决策。', category: 'viticulture' },
  { id: 'fermentation', label: '发酵科学', description: '酒精发酵、苹乳发酵与红白工艺。', category: 'winemaking' },
  { id: 'aging-texture', label: '陈年与质地', description: '橡木桶、酒泥与口感塑造。', category: 'winemaking' },
  { id: 'stability-hygiene', label: '稳定与卫生', description: '下胶、过滤与微生物控制。', category: 'winemaking' },
  { id: 'special-styles', label: '特色工艺', description: '起泡、甜酒与特殊技法。', category: 'winemaking' },
  { id: 'regional-cases', label: '产区案例', description: '把工艺放回具体产区。', category: 'winemaking' },
];

export const SUBCATEGORY_CLUSTERS: Record<string, string> = {
  biology: 'vine-physiology',
  vineyard_establishment: 'vine-physiology',
  viticultural_practices: 'vine-physiology',
  soil: 'terroir-climate',
  climate: 'terroir-climate',
  topography: 'terroir-climate',
  terroir_case_studies: 'terroir-climate',
  climate_change: 'terroir-climate',
  vineyard_health_ipm: 'vine-health',
  sustainable_viticulture: 'vine-health',
  ripening_harvest: 'ripening-harvest',
  human_factors: 'human-factors',
  fermentation_science: 'fermentation',
  malolactic_fermentation: 'fermentation',
  red_winemaking: 'fermentation',
  white_winemaking: 'fermentation',
  oak_aging: 'aging-texture',
  lees_management: 'aging-texture',
  stabilization_filtration: 'stability-hygiene',
  hygiene_control: 'stability-hygiene',
  sparkling_wine_production: 'special-styles',
  sweet_wine_production: 'special-styles',
  special_techniques: 'special-styles',
  regional_case_studies: 'regional-cases',
};

const FALLBACK: Record<string, string> = {
  viticulture: 'vine-physiology',
  winemaking: 'fermentation',
};

export function clusterIdFor(category: string, subcategory?: string): string {
  if (subcategory && SUBCATEGORY_CLUSTERS[subcategory]) return SUBCATEGORY_CLUSTERS[subcategory];
  return FALLBACK[category] ?? 'vine-physiology';
}

/** Group articles into clusters, preserving the definition order. */
export function buildKnowledgeClusters(articles: ClusterArticle[], base: string): TopicCluster[] {
  const withHub = (category: string) => `${base}knowledge/${category === 'viticulture' ? 'viticulture' : 'winemaking'}/`;
  const buckets = new Map<string, ClusterArticle[]>();
  for (const article of articles) {
    const clusterId = clusterIdFor(article.category, article.subcategory);
    const bucket = buckets.get(clusterId) ?? [];
    bucket.push(article);
    buckets.set(clusterId, bucket);
  }
  return CLUSTER_DEFS.filter((def) => (buckets.get(def.id) ?? []).length > 0).map((def) => ({
    ...def,
    hubHref: withHub(def.category),
    members: (buckets.get(def.id) ?? [])
      .sort((a, b) => a.id.localeCompare(b.id))
      .map((a) => ({ id: a.id, title: a.title_zh, href: `${base}knowledge/${a.id.toLowerCase()}/` })),
  }));
}

/** Cluster containing a given article, or null when unknown. */
export function clusterOfArticle(articleId: string, clusters: TopicCluster[]): TopicCluster | null {
  return clusters.find((c) => c.members.some((m) => m.id === articleId)) ?? null;
}
