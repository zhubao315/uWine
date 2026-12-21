#!/usr/bin/env python3
"""
Generate TypeScript constants from feature-status.yaml for Astro build integration.

This script reads the single source of truth (docs/product/feature-status.yaml)
and generates a TypeScript file that can be imported by React components and
Astro pages for consistent feature status display across the entire site.

Usage:
    python3 scripts/generate_feature_status.py
    
Output:
    apps/site/src/lib/feature-status.generated.ts
"""

import yaml
from pathlib import Path
from datetime import datetime


def load_feature_matrix():
    """Load and parse the feature status YAML file.

    The YAML has a top-level ``cross_cutting`` block (features that span
    modules, e.g. site-wide search) alongside ``modules``. The generated TS
    interface only declares ``modules``, so cross_cutting is folded into
    modules under its own key here rather than leaking an unknown property.
    """
    yaml_path = Path("docs/product/feature-status.yaml")

    if not yaml_path.exists():
        raise FileNotFoundError(f"Feature matrix not found: {yaml_path}")

    with open(yaml_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    cross_cutting = data.pop('cross_cutting', None) or {}
    for key, block in cross_cutting.items():
        # Each cross-cutting group carries a flat list of features; wrap it so
        # it matches the Module shape (name/name_en/status/maturity/description).
        data['modules'][f'cross_{key}'] = {
            'name': f'跨模块 · {key}',
            'name_en': key,
            'status': 'live',
            'maturity': 7.0,
            'description': '跨模块共享能力（搜索、导航等），由全站统一维护。',
            'features': block.get('features', []),
        }
    return data



def generate_typescript(matrix):
    """Generate TypeScript constants from the parsed YAML."""
    
    # Start with header comment
    ts_content = """/**
 * AUTO-GENERATED FILE — DO NOT EDIT MANUALLY
 * 
 * Generated from: docs/product/feature-status.yaml
 * Generated at: {timestamp}
 * 
 * To update: Modify the YAML file and re-run this script.
 */

""".format(timestamp=datetime.now().isoformat())
    
    # Add type definitions
    ts_content += """export type FeatureStatus = 'completed' | 'in-progress' | 'broken' | 'planned' | 'deprecated' | 'not-planned' | 'local-rules-only' | 'not-configured';

export type ModuleStatus = 'live' | 'partial' | 'placeholder' | 'planned' | 'deprecated';

export interface Feature {
  id: string;
  name: string;
  status: FeatureStatus;
  verified: boolean;
  limitations: string[];
  next_steps: string[];
  resolution_note?: string;
}

export interface Module {
  name: string;
  name_en: string;
  status: ModuleStatus;
  maturity: number;
  description: string;
  features: Feature[];
}

export interface FeatureMatrix {
  version: string;
  last_updated: string;
  modules: Record<string, Module>;
}

"""
    
    # Convert matrix to JSON for embedding
    import json
    ts_content += f"export const FEATURE_MATRIX: FeatureMatrix = {json.dumps(matrix, indent=2, ensure_ascii=False)};\n\n"
    
    # Add helper functions
    ts_content += """/**
 * Find a feature by its ID across all modules.
 */
export function findFeature(featureId: string): Feature | null {
  for (const module of Object.values(FEATURE_MATRIX.modules)) {
    const feature = module.features.find(f => f.id === featureId);
    if (feature) return feature;
  }
  return null;
}

/**
 * Get all features with a specific status.
 */
export function getFeaturesByStatus(status: FeatureStatus): Feature[] {
  const results: Feature[] = [];
  for (const module of Object.values(FEATURE_MATRIX.modules)) {
    results.push(...module.features.filter(f => f.status === status));
  }
  return results;
}

/**
 * Get human-readable status text in Chinese.
 */
export function getStatusText(status: FeatureStatus): string {
  const statusMap: Record<FeatureStatus, string> = {
    'completed': '已完成',
    'in-progress': '进行中',
    'broken': '存在问题',
    'planned': '规划中',
    'deprecated': '已废弃',
    'not-planned': '暂不计划',
    'local-rules-only': '本地规则版',
    'not-configured': '未配置'
  };
  return statusMap[status] || status;
}

/**
 * Get appropriate icon for status (emoji or SVG path).
 */
export function getStatusIcon(status: FeatureStatus): string {
  const iconMap: Record<FeatureStatus, string> = {
    'completed': '✅',
    'in-progress': '🔄',
    'broken': '❌',
    'planned': '📋',
    'deprecated': '⚠️',
    'not-planned': '🚫',
    'local-rules-only': '🔄',
    'not-configured': '❌'
  };
  return iconMap[status] || '❓';
}

/**
 * Check if a feature is fully operational (completed + verified).
 */
export function isOperational(featureId: string): boolean {
  const feature = findFeature(featureId);
  return feature?.status === 'completed' && feature.verified === true;
}

"""
    
    return ts_content


def main():
    """Main execution flow."""
    print("🔄 Generating feature status TypeScript constants...")
    
    # Load YAML
    matrix = load_feature_matrix()
    print(f"✅ Loaded feature matrix v{matrix['version']}")
    
    # Generate TypeScript
    ts_content = generate_typescript(matrix)
    
    # Write output
    output_path = Path("apps/site/src/lib/feature-status.generated.ts")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(ts_content)
    
    print(f"✅ Generated {output_path}")
    print(f"   Size: {len(ts_content)} bytes")
    print(f"   Modules: {len(matrix['modules'])}")
    print(f"   Total features: {sum(len(m['features']) for m in matrix['modules'].values())}")


if __name__ == "__main__":
    main()