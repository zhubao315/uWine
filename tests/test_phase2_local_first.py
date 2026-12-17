"""Tests for Phase 2 local-first features: user profile, enhanced cellar, collections."""
import unittest
from pathlib import Path


class TestUserProfileModule(unittest.TestCase):
    """Test user profile management (client-side only)."""
    
    def test_module_exists(self):
        """Verify user-profile.ts was created."""
        path = Path("apps/site/src/lib/user-profile.ts")
        self.assertTrue(path.exists(), "user-profile.ts not found")
        
        content = path.read_text(encoding="utf-8")
        self.assertIn("export function getUserProfile", content)
        self.assertIn("export function saveUserProfile", content)
        self.assertIn("ONBOARDING_QUESTIONS", content)
    
    def test_types_defined(self):
        """Check that TypeScript types are properly defined."""
        path = Path("apps/site/src/lib/user-profile.ts")
        content = path.read_text(encoding="utf-8")
        
        required_types = [
            "interface TastePreferences",
            "interface PrivacySettings", 
            "interface UserProfile",
            "export interface OnboardingQuestion",
        ]
        
        for type_def in required_types:
            self.assertIn(type_def, content, f"Missing type: {type_def}")


class TestCellarManagerModule(unittest.TestCase):
    """Test enhanced cellar manager with V2 schema."""
    
    def test_module_exists(self):
        """Verify cellar-manager.ts was created."""
        path = Path("apps/site/src/lib/cellar-manager.ts")
        self.assertTrue(path.exists(), "cellar-manager.ts not found")
        
        content = path.read_text(encoding="utf-8")
        self.assertIn("export function getCellar", content)
        self.assertIn("export function addCellarEntry", content)
        self.assertIn("interface CellarEntryV2", content)
    
    def test_v2_schema_fields(self):
        """Check that V2 schema includes all enhanced fields."""
        path = Path("apps/site/src/lib/cellar-manager.ts")
        content = path.read_text(encoding="utf-8")
        
        required_fields = [
            "purchaseInfo?: PurchaseInfo",
            "storageInfo?: StorageInfo",
            "drinkingWindow?: DrinkingWindow",
            "tags?: string[]",
            "linkedTastingNotes?: string[]",
        ]
        
        for field in required_fields:
            self.assertIn(field, content, f"Missing field: {field}")
    
    def test_migration_from_v1(self):
        """Verify migration logic exists."""
        path = Path("apps/site/src/lib/cellar-manager.ts")
        content = path.read_text(encoding="utf-8")
        
        self.assertIn("migrateFromV1", content)
        self.assertIn("CELLAR_KEY_V1", content)


class TestCloudSyncModule(unittest.TestCase):
    """Test cloud sync adapter interface."""
    
    def test_module_exists(self):
        """Verify cloud-sync.ts was created."""
        path = Path("apps/site/src/lib/cloud-sync.ts")
        self.assertTrue(path.exists(), "cloud-sync.ts not found")
        
        content = path.read_text(encoding="utf-8")
        self.assertIn("export interface CloudSyncAdapter", content)
        self.assertIn("class LocalStorageAdapter", content)
        self.assertIn("createSyncAdapter", content)
    
    def test_interface_methods(self):
        """Check that adapter interface has required methods."""
        path = Path("apps/site/src/lib/cloud-sync.ts")
        content = path.read_text(encoding="utf-8")
        
        required_methods = [
            "isAvailable(): boolean",
            "push(userId: string",
            "pull(userId: string)",
        ]
        
        for method in required_methods:
            self.assertIn(method, content, f"Missing method: {method}")


class TestDocumentation(unittest.TestCase):
    """Verify Phase 2 documentation exists."""
    
    def test_plan_document_exists(self):
        """Check PHASE2_LOCAL_FIRST_PLAN.md was created."""
        path = Path("docs/sommelier/PHASE2_LOCAL_FIRST_PLAN.md")
        self.assertTrue(path.exists(), "Phase 2 plan not found")
        
        content = path.read_text(encoding="utf-8")
        self.assertIn("Local-first", content)
        self.assertIn("CloudSync", content)
        self.assertIn("模块 1", content)


if __name__ == "__main__":
    unittest.main()
