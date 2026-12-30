"""The internal model runtime must reject Open Babel before importing CUDA."""

from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'integrations/atomworks-studio/scripts'))
import runtime_setup
from source_integrity import verify_source
from test_runtime_recipe import RecipeTests


class OpenBabelProbeTests(RecipeTests):
    def test_installed_openbabel_fails_before_cuda(self):
        distribution = SimpleNamespace(metadata={'Name': 'OpenBabel_Wheel'})
        with patch('importlib.metadata.distributions', return_value=[distribution]):
            result = self.probe()
        self.assertFalse(result['checks']['dependencies'])
        self.assertFalse(result['checks']['cuda'])
        self.assertTrue(any('Open Babel' in detail for detail in result['details']))

    def test_importable_openbabel_without_metadata_fails(self):
        with patch('importlib.util.find_spec', return_value=object()):
            result = self.probe()
        self.assertFalse(result['checks']['dependencies'])
        self.assertFalse(result['checks']['cuda'])


class OpenBabelInstallTests(unittest.TestCase):
    def test_contaminated_profile_refuses_before_bootstrap(self):
        profile = dict(runtime_setup.PROFILE, packages=runtime_setup.PROFILE['packages'] | {'openbabel-wheel': '3.1.1.23'})
        with tempfile.TemporaryDirectory() as directory, patch.object(runtime_setup, 'bootstrap') as bootstrap:
            with self.assertRaisesRegex(ValueError, 'Open Babel'):
                runtime_setup.install(Path(directory), profile=profile, run=Mock())
            bootstrap.assert_not_called()

    def test_internal_profile_uses_released_chemistry_stack(self):
        profile = runtime_setup.PROFILE
        self.assertEqual(profile['distribution_scope'], 'internal_testing')
        self.assertEqual(profile['packages']['tmol'], '1.1.0')
        self.assertEqual(profile['packages']['atomworks'], '3.1.2')
        self.assertEqual(profile['packages']['biotite'], '2.0.0')
        self.assertFalse(any('openbabel' in name.lower().replace('_', '-') for name in profile['packages']))


class PrivateSourceSubmoduleTests(unittest.TestCase):
    def test_only_empty_atomworks_gitlink_is_accepted(self):
        tree = b'160000 commit ' + b'a' * 40 + b'\tlib/atomworks\0'
        with tempfile.TemporaryDirectory() as directory, patch('subprocess.check_output', return_value=tree):
            root = Path(directory)
            submodule = root / 'lib/atomworks'
            submodule.mkdir(parents=True)
            self.assertTrue(verify_source(root, 'b' * 40))
            (submodule / 'payload.py').write_text('raise RuntimeError("unexpected submodule code")')
            with self.assertRaisesRegex(ValueError, 'uninitialized'):
                verify_source(root, 'b' * 40)

    def test_external_container_link_requires_exact_explicit_review(self):
        import hashlib
        target = '/unavailable/private-image.sif'
        digest = hashlib.sha1(b'blob ' + str(len(target)).encode() + b'\0' + target.encode()).hexdigest()
        relative = '.ipd/apptainer/latent-dev.sif'
        tree = f'120000 blob {digest}\t{relative}\0'.encode()
        with tempfile.TemporaryDirectory() as directory, patch('subprocess.check_output', return_value=tree):
            root = Path(directory)
            link = root / relative
            link.parent.mkdir(parents=True)
            link.symlink_to(target)
            with self.assertRaisesRegex(ValueError, 'escapes'):
                verify_source(root, 'b' * 40)
            self.assertTrue(verify_source(root, 'b' * 40, inert_links={relative: target}))
            with self.assertRaisesRegex(ValueError, 'escapes'):
                verify_source(root, 'b' * 40, inert_links={relative: '/different.sif'})


if __name__ == '__main__':
    unittest.main()
