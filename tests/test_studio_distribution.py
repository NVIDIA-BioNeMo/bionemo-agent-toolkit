"""Check Git-installable assets without rebuilding or downloading Studio."""
import base64
import hashlib
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "integrations/atomworks-studio"
AGGREGATE = ROOT / "skills/bionemo-agent-toolkit/atomworks-studio"
ASSETS = (
    "studio-upstream.html",
    "studio-upstream.provenance.json",
    "studio-upstream.NOTICES.txt",
    "STUDIO_LICENSE.md",
)


class StudioDistributionTests(unittest.TestCase):
    def test_git_plugin_contains_matching_nonempty_assets(self):
        # Explicit presence checks matter: two equally unbuilt trees must fail.
        for name in ASSETS:
            with self.subTest(asset=name):
                paths = [base / "assets" / name for base in (SOURCE, AGGREGATE)]
                for path in paths:
                    self.assertFalse(path.is_symlink(), str(path))
                    self.assertTrue(path.is_file(), f"Missing Git-distributed asset: {path}")
                    self.assertGreater(path.stat().st_size, 0, str(path))
                self.assertEqual(
                    hashlib.sha256(paths[0].read_bytes()).hexdigest(),
                    hashlib.sha256(paths[1].read_bytes()).hexdigest(),
                    f"Run plugin_sync.py after rebuilding {name}",
                )
        html = (SOURCE / "assets/studio-upstream.html").read_text()
        self.assertGreater(len(html), 1_000_000, "Expected the bundled editor, not a placeholder")
        self.assertIn("<script>", html)
        self.assertIn("BSD 3-Clause", (SOURCE / "assets/STUDIO_LICENSE.md").read_text())

    def test_plugin_contains_runtime_without_development_files(self):
        self.assertEqual({p.name for p in AGGREGATE.iterdir()}, {
            'README.md', 'start_server', 'requirements.txt',
            'editor-requirements.txt', 'assets', 'scripts',
        })
        self.assertEqual({p.name for p in (AGGREGATE / 'assets').iterdir()}, set(ASSETS))
        expected = {p.name for p in (SOURCE / 'scripts').iterdir()
                    if p.suffix in {'.py', '.json', '.lock'} and p.name != 'preview.py'}
        actual = {p.name for p in (AGGREGATE / 'scripts').iterdir()
                  if p.name != '__pycache__'}
        self.assertEqual(actual, expected)
        for name in expected:
            self.assertEqual((SOURCE / 'scripts' / name).read_bytes(),
                             (AGGREGATE / 'scripts' / name).read_bytes(), name)
        self.assertTrue((AGGREGATE / 'start_server').stat().st_mode & 0o111)

    def test_provenance_matches_public_source_build_pin(self):
        provenance = json.loads((SOURCE / "assets/studio-upstream.provenance.json").read_text())
        build = (SOURCE / "build-upstream.mjs").read_text()
        pin = re.search(r'const pin = "([0-9a-f]{40})";', build)
        self.assertIsNotNone(pin)
        self.assertEqual(provenance["commit"], pin.group(1))
        self.assertEqual(provenance["repository"], "https://github.com/RosettaCommons/atomworks-studio")
        self.assertEqual(provenance["tag"], "v0.0.14")
        self.assertIs(provenance["sourceEdited"], False)

    def test_notice_inventory_matches_distributed_artifacts(self):
        provenance = json.loads((SOURCE / "assets/studio-upstream.provenance.json").read_text())
        for name, field in (("studio-upstream.html", "html_sha256"),
                            ("studio-upstream.NOTICES.txt", "notices_sha256")):
            self.assertEqual(hashlib.sha256((SOURCE / "assets" / name).read_bytes()).hexdigest(), provenance[field])
        html = (SOURCE / "assets/studio-upstream.html").read_text()
        wasm = re.search(r'atob\("([A-Za-z0-9+/=]+)"\)', html)
        self.assertIsNotNone(wasm)
        self.assertEqual(hashlib.sha256(base64.b64decode(wasm.group(1))).hexdigest(), provenance["rust"]["wasm_sha256"])
        crates = {p["name"] for p in provenance["rust"]["packages"]}
        self.assertTrue({"wasm-bindgen", "serde-wasm-bindgen"} <= crates)
        notices = (SOURCE / "assets/studio-upstream.NOTICES.txt").read_text()
        for package in provenance["rust"]["packages"]:
            self.assertIn(package["name"] + "@" + package["version"], notices)
            self.assertTrue(package["notices"])

    def test_standalone_rfd4_skills_keep_full_licenses(self):
        source = ROOT / "open-models-skills/rfd4-proteina"
        skills = sorted(p.parent for p in source.glob("*/SKILL.md"))
        self.assertEqual(len(skills), 9)
        for skill in skills:
            license_text = (skill / "LICENSE").read_text()
            self.assertIn((ROOT / "LICENSE-CC-BY-4.0").read_text(), license_text)
            if (skill / "scripts").is_dir():
                self.assertIn((ROOT / "LICENSE-RFD4-BSD-3-CLAUSE").read_text(), license_text)
            notice = (skill / "NOTICE").read_text()
            self.assertIn(skill.name, notice)
            self.assertIn("NOTICE AND DISCLAIMER", notice)
            self.assertIn("BSD-3-Clause", notice)
            self.assertIn("CC-BY-4.0", notice)
            generated_notice = ROOT / "skills/bionemo-agent-toolkit/skills" / skill.name / "NOTICE"
            self.assertEqual(generated_notice.read_text(), notice)
            exported = ROOT / "skills/bionemo-agent-toolkit/skills" / skill.name / "LICENSE"
            self.assertEqual(exported.read_text(), license_text)
        for name in ("NOTICE", "LICENSE-RFD4-BSD-3-CLAUSE"):
            self.assertEqual((ROOT / name).read_bytes(), (AGGREGATE.parent / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
