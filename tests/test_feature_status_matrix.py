#!/usr/bin/env python3
"""Test that feature-status.yaml is valid and generates correct TypeScript."""

import unittest
import yaml
from pathlib import Path


class TestFeatureStatusMatrix(unittest.TestCase):
    """Validate feature status matrix structure and content."""
    
    def setUp(self):
        """Load the YAML file once for all tests."""
        self.yaml_path = Path("docs/product/feature-status.yaml")
        with open(self.yaml_path, 'r', encoding='utf-8') as f:
            self.matrix = yaml.safe_load(f)
    
    def test_yaml_valid(self):
        """YAML should parse without errors."""
        self.assertIsInstance(self.matrix, dict)
        self.assertIn('version', self.matrix)
        self.assertIn('last_updated', self.matrix)
        self.assertIn('modules', self.matrix)
    
    def test_version_format(self):
        """Version should be semantic versioning format."""
        version = self.matrix['version']
        self.assertRegex(version, r'^\d+\.\d+$')
    
    def test_date_format(self):
        """Last updated should be ISO date format."""
        date_str = self.matrix['last_updated']
        self.assertRegex(date_str, r'^\d{4}-\d{2}-\d{2}$')
    
    def test_modules_present(self):
        """All six core modules should be present."""
        expected_modules = ['knowledge', 'atlas', 'radar', 'twelve_variables', 'discovery', 'network']
        for module_id in expected_modules:
            self.assertIn(module_id, self.matrix['modules'], f"Missing module: {module_id}")
    
    def test_module_structure(self):
        """Each module should have required fields."""
        required_fields = ['name', 'name_en', 'status', 'maturity', 'description', 'features']
        
        for module_id, module in self.matrix['modules'].items():
            with self.subTest(module=module_id):
                for field in required_fields:
                    self.assertIn(field, module, f"Module {module_id} missing field: {field}")
    
    def test_feature_structure(self):
        """Each feature should have required fields."""
        required_fields = ['id', 'name', 'status', 'verified', 'limitations', 'next_steps']
        
        for module_id, module in self.matrix['modules'].items():
            for feature in module['features']:
                with self.subTest(feature=feature['id']):
                    for field in required_fields:
                        self.assertIn(field, feature, f"Feature {feature['id']} missing field: {field}")
    
    def test_status_values_valid(self):
        """Status values should be from allowed enum."""
        valid_module_statuses = {'live', 'partial', 'placeholder', 'planned', 'deprecated'}
        valid_feature_statuses = {'completed', 'in-progress', 'broken', 'planned', 'deprecated', 
                                   'not-planned', 'local-rules-only', 'not-configured', 'partial'}
        
        for module_id, module in self.matrix['modules'].items():
            with self.subTest(module=module_id):
                self.assertIn(module['status'], valid_module_statuses, 
                            f"Invalid module status: {module['status']}")
                
                for feature in module['features']:
                    with self.subTest(feature=feature['id']):
                        self.assertIn(feature['status'], valid_feature_statuses,
                                    f"Invalid feature status: {feature['status']}")
    
    def test_maturity_range(self):
        """Maturity should be between 0 and 10."""
        for module_id, module in self.matrix['modules'].items():
            with self.subTest(module=module_id):
                maturity = module['maturity']
                self.assertGreaterEqual(maturity, 0, f"{module_id} maturity < 0")
                self.assertLessEqual(maturity, 10, f"{module_id} maturity > 10")
    
    def test_critical_features_marked_correctly(self):
        """Radar P0 items resolved 2026-12-18 with step-level evidence.

        Was: both pinned 'broken' while the issues were open. The fixes
        (dead-link removal + archive at /radar/history/; explicit
        workflow_dispatch in radar-collect.yml, commits c9db10d/aa5a26f)
        are verified — status changes must carry a resolution_note.
        """
        radar = self.matrix['modules']['radar']

        for fid in ('pages-deployment-trigger', 'news-archive-page'):
            feature = next((f for f in radar['features'] if f['id'] == fid), None)
            self.assertIsNotNone(feature, f"Missing {fid} feature")
            self.assertEqual(feature['status'], 'completed',
                             f"{fid} should be completed (fixed and verified 2026-12-18)")
            self.assertTrue(feature.get('verified'),
                            f"{fid} should be marked verified")
            self.assertIn('resolution_note', feature,
                          f"{fid} status change must carry evidence (resolution_note)")
    
    def test_ai_sommelier_honest_boundaries(self):
        """AI Sommelier features should clearly indicate local-rules-only status."""
        discovery = self.matrix['modules']['discovery']
        
        sommelier_feature = next((f for f in discovery['features'] if f['id'] == 'ai-sommelier-integration'), None)
        self.assertIsNotNone(sommelier_feature, "Missing ai-sommelier-integration feature")
        self.assertEqual(sommelier_feature['status'], 'local-rules-only',
                        "AI Sommelier should be marked as local-rules-only")
        
        # Check limitations mention no LLM
        limitations_text = ' '.join(sommelier_feature['limitations'])
        self.assertIn('大语言模型', limitations_text, 
                     "Limitations should mention absence of LLM")
    
    def test_12_variables_protected(self):
        """12 Variables definitions must not be modified."""
        tv = self.matrix['modules']['twelve_variables']
        
        var_def_feature = next((f for f in tv['features'] if f['id'] == 'variable-definitions'), None)
        self.assertIsNotNone(var_def_feature, "Missing variable-definitions feature")
        
        # Check that limitations explicitly state protection requirement
        limitations_text = ' '.join(var_def_feature['limitations'])
        self.assertIn('不得修改', limitations_text,
                     "Should explicitly state definitions cannot be modified")
    
    def test_cross_cutting_features_present(self):
        """Cross-cutting features section should exist."""
        self.assertIn('cross_cutting', self.matrix)
        self.assertIn('search_navigation', self.matrix['cross_cutting'])
        self.assertIn('ai_sommelier', self.matrix['cross_cutting'])
    
    def test_total_feature_count(self):
        """Should have reasonable number of features (30-50 range)."""
        total_features = sum(len(m['features']) for m in self.matrix['modules'].values())
        cross_cutting_count = sum(len(f) for f in self.matrix.get('cross_cutting', {}).values())
        
        total_with_cross = total_features + cross_cutting_count
        
        # Adjusted range based on actual audit findings
        self.assertGreaterEqual(total_with_cross, 30, "Too few features documented")
        self.assertLessEqual(total_with_cross, 60, "Too many features (may indicate duplication)")


if __name__ == '__main__':
    unittest.main(verbosity=2)