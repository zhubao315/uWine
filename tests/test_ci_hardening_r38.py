"""R38 acceptance tests: CI/security hardening and dependency audit."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
DEPENDABOT = ROOT / ".github" / "dependabot.yml"
REQUIREMENTS = ROOT / "requirements-dev.txt"
AUDIT_DOC = ROOT / "docs" / "security" / "DEPENDENCY_AUDIT.md"

spec = importlib.util.spec_from_file_location("security_scan", ROOT / "scripts" / "security_scan.py")
security_scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(security_scan)


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def iter_steps(workflow: dict):
    for job in (workflow.get("jobs") or {}).values():
        for step in job.get("steps") or []:
            yield job, step


class TestWorkflowHardening(unittest.TestCase):
    def test_workflows_exist(self):
        self.assertGreaterEqual(len(WORKFLOWS), 4)

    def test_every_workflow_declares_permissions_and_concurrency(self):
        for path in WORKFLOWS:
            wf = load(path)
            self.assertIn("permissions", wf, path.name)
            self.assertIn("concurrency", wf, path.name)

    def test_every_job_has_a_timeout(self):
        for path in WORKFLOWS:
            for name, job in (load(path).get("jobs") or {}).items():
                self.assertIn("timeout-minutes", job, f"{path.name}:{name}")

    def test_no_pull_request_target(self):
        for path in WORKFLOWS:
            self.assertNotIn("pull_request_target", path.read_text(encoding="utf-8"), path.name)

    def test_only_github_owned_actions(self):
        for path in WORKFLOWS:
            for _, step in iter_steps(load(path)):
                uses = step.get("uses")
                if uses:
                    self.assertTrue(uses.startswith("actions/"), f"{path.name}: {uses}")

    def test_node_and_python_versions_are_consistent(self):
        for path in WORKFLOWS:
            for _, step in iter_steps(load(path)):
                uses = step.get("uses", "")
                with_ = step.get("with") or {}
                if uses.startswith("actions/setup-node"):
                    self.assertEqual(str(with_.get("node-version")), "24", path.name)
                if uses.startswith("actions/setup-python"):
                    self.assertEqual(str(with_.get("python-version")), "3.11", path.name)

    def test_read_only_checkouts_drop_credentials(self):
        for path in WORKFLOWS:
            wf = load(path)
            if (wf.get("permissions") or {}).get("contents") != "read":
                continue
            for _, step in iter_steps(wf):
                if str(step.get("uses", "")).startswith("actions/checkout"):
                    self.assertEqual((step.get("with") or {}).get("persist-credentials"), False, path.name)

    def test_no_npm_install_and_no_event_interpolation_in_shell(self):
        for path in WORKFLOWS:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("npm install", text, path.name)
            # Expressions in `env:` are fine; interpolating event payloads into
            # a shell command is the script-injection vector we forbid.
            for _, step in iter_steps(load(path)):
                run = step.get("run")
                if run:
                    self.assertNotIn("${{ github.event", run, path.name)

    def test_pages_deploy_permissions_are_scoped_to_deploy(self):
        wf = load(ROOT / ".github" / "workflows" / "pages.yml")
        self.assertEqual(wf.get("permissions"), {"contents": "read"})
        self.assertEqual(wf["jobs"]["deploy"]["permissions"], {"pages": "write", "id-token": "write"})

    def test_radar_uses_gh_cli_dispatch(self):
        text = (ROOT / ".github" / "workflows" / "radar-collect.yml").read_text(encoding="utf-8")
        self.assertIn("gh workflow run pages.yml", text)
        self.assertNotIn("benc-uk", text)

    def test_ci_runs_security_and_generated_artifact_checks(self):
        text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        for command in (
            "security_scan.py --check",
            "governance_check.py --check",
            "js_budget.py --dist dist --check",
            "docs_check.py --dist dist --check",
        ):
            self.assertIn(command, text)


class TestSupplyChain(unittest.TestCase):
    def test_dependabot_covers_actions_npm_and_pip(self):
        data = load(DEPENDABOT)
        ecosystems = {u["package-ecosystem"] for u in data["updates"]}
        self.assertEqual(ecosystems, {"github-actions", "npm", "pip"})
        for update in data["updates"]:
            self.assertEqual(update["schedule"]["interval"], "weekly")

    def test_requirements_are_ranged_and_tracked(self):
        text = REQUIREMENTS.read_text(encoding="utf-8")
        self.assertIn("PyYAML", text)
        self.assertIn("jsonschema", text)
        for line in text.splitlines():
            if line.strip():
                self.assertRegex(line, r"^[A-Za-z].*[<>=]")

    def test_dependency_audit_documents_real_findings(self):
        text = AUDIT_DOC.read_text(encoding="utf-8")
        for phrase in ("9 个漏洞", "critical", "astro@7.5.2", "不做强制大版本升级", "pip-audit"):
            self.assertIn(phrase, text)


class TestSecretScanner(unittest.TestCase):
    def test_repo_has_no_secret_shaped_strings(self):
        self.assertEqual(security_scan.scan(ROOT), [])

    def test_planted_secrets_are_found_and_masked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "leak.txt").write_text(
                "token ghp_" + "A" * 36 + "\npassword = \"supersecretvalue123\"\n",
                encoding="utf-8",
            )
            hits = security_scan.scan(root)
            kinds = {h["kind"] for h in hits}
            self.assertIn("github-token", kinds)
            self.assertIn("generic-secret", kinds)
            for hit in hits:
                self.assertNotIn("A" * 36, hit["match"])
                self.assertIn("…", hit["match"])

    def test_clean_tree_has_no_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.md").write_text("no credentials here, just prose\n", encoding="utf-8")
            self.assertEqual(security_scan.scan(root), [])

    def test_check_mode_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(security_scan.main(["--check", "--root", str(root)]), 0)
            (root / "bad.txt").write_text("AKIA" + "B" * 16 + "\n", encoding="utf-8")
            self.assertEqual(security_scan.main(["--check", "--root", str(root)]), 1)


if __name__ == "__main__":
    unittest.main()
