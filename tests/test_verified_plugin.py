# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Guard the release copy without executing skills, services or models."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_verified_plugin import check_release, evaluation_evidence, file_inventory, inventory_digest


class VerifiedPluginTests(unittest.TestCase):
    def test_imported_release_matches_reviewed_bytes_and_signed_resources(self):
        result = check_release(ROOT)
        self.assertEqual(result['status'], 'snapshot_matches')

    def test_marketplace_preserves_existing_plugin_and_lists_verified_release(self):
        marketplace = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        entries = {entry['name']: entry['source'] for entry in marketplace['plugins']}
        self.assertEqual(entries['bionemo-agent-toolkit'], './skills/bionemo-agent-toolkit')
        self.assertEqual(entries['nvidia-bionemo'], './verified-plugins/nvidia-bionemo')
        for name, relative in entries.items():
            path = ROOT / relative
            manifest = json.loads((path / '.claude-plugin/plugin.json').read_text())
            self.assertEqual(manifest['name'], name)

    def test_old_benchmark_and_absent_results_are_disclosed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'BENCHMARK.md').write_text('> Self-assessed · v0.2.1 · 28 tasks\n')
            evidence = evaluation_evidence(root, file_inventory(root), '0.2.3')
            self.assertEqual(evidence['benchmark_version'], '0.2.1')
            self.assertFalse(evidence['benchmark_matches_release'])
            self.assertEqual(evidence['canonical_result_files'], [])
            (root / 'BENCHMARK.md').write_text('> v0.2.3 · 26 tasks\n')
            (root / 'eval-result.json').write_text('{}')
            evidence = evaluation_evidence(root, file_inventory(root), '0.2.3')
            self.assertTrue(evidence['benchmark_matches_release'])
            self.assertEqual(evidence['canonical_result_files'], ['eval-result.json'])

    def test_content_additions_removals_and_executable_mode_changes_alter_identity(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / 'example.py'
            path.write_bytes(b'print(1)\n')
            path.chmod(0o644)
            original = inventory_digest(file_inventory(root))
            path.write_bytes(b'print(2)\n')
            self.assertNotEqual(inventory_digest(file_inventory(root)), original)
            path.write_bytes(b'print(1)\n')
            path.chmod(0o755)
            self.assertNotEqual(inventory_digest(file_inventory(root)), original)
            path.chmod(0o644)
            extra = root / 'extra.json'
            extra.write_text('{}')
            self.assertNotEqual(inventory_digest(file_inventory(root)), original)
            extra.unlink()
            self.assertEqual(inventory_digest(file_inventory(root)), original)
            path.unlink()
            self.assertNotEqual(inventory_digest(file_inventory(root)), original)

    def test_lfs_pointer_is_not_a_distributable_asset(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'asset.html').write_text(
                'version https://git-lfs.github.com/spec/v1\noid sha256:' + '0' * 64 + '\nsize 1\n')
            with self.assertRaisesRegex(ValueError, 'Unmaterialized LFS'):
                file_inventory(root)

    @unittest.skipIf(sys.platform == 'win32', 'Symlink creation needs Windows privileges')
    def test_link_cannot_replace_a_bundled_resource(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'asset').symlink_to('/outside-the-release')
            with self.assertRaisesRegex(ValueError, 'Symlink'):
                file_inventory(root)


if __name__ == '__main__':
    unittest.main()
