import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("builder", Path(__file__).with_name("build_publications.py"))
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class PublicationsTest(unittest.TestCase):
    def test_reproducible_build_and_navigation(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            paths = builder.build(output)
            before = {p: (output / p).read_bytes() for p in paths}
            builder.build(output)
            self.assertEqual(before, {p: (output / p).read_bytes() for p in paths})
            page = (output / "ProjectBench/index.html").read_text(encoding="utf-8")
            self.assertIn('href="ProjectBench/specs.html"', page)
            self.assertIn('aria-current="page"', page)
            self.assertIn('lang="es" data-project-content', page)
            self.assertNotIn('>Descargar ', page)
            self.assertIn('href="https://github.com/CctrGy/ProjectBench"', page)
            listing = (output / "projects.html").read_text(encoding="utf-8")
            for slug in ("lanctl", "gitdroid", "PortWaver", "ProjectBench"):
                self.assertIn('href="' + slug + '/"', listing)
            self.assertEqual(listing.count('href="ProjectBench/"'), 1)
            contact = (output / 'contact.html').read_text(encoding='utf-8')
            self.assertIn('href="https://github.com/CctrGy/ProjectBench/issues"', contact)
            self.assertEqual(contact.count('<h2>ProjectBench</h2>'), 1)
            catalogue = json.loads((output / 'publications/catalog.json').read_text(encoding='utf-8'))
            source = catalogue['1ef3736d-9a9d-4eaa-80b3-10607fc1934b']['source']
            self.assertEqual(source['repository'], 'https://github.com/CctrGy/ProjectBench')
            self.assertEqual(source['status'], 'git-verified')
            self.assertRegex(source['commit'], r'^[0-9a-f]{40}$')

    def test_invalid_source_fails_before_output(self):
        original = builder.ROOT
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "site"
                shutil.copytree(original, root, ignore=shutil.ignore_patterns("__pycache__", "build"))
                builder.ROOT = root
                source = root / "publications/ProjectBench/.web/publication.json"
                value = json.loads(source.read_text(encoding="utf-8"))
                value["locales"]["es"]["overview"] = "content/../../../secret.md"
                source.write_text(json.dumps(value), encoding="utf-8")
                with self.assertRaises(ValueError):
                    builder.build(root / "preview")
                self.assertFalse((root / "preview").exists())
                value["locales"]["es"]["overview"] = "content/es/overview.md"
                value["repository_url"] = "javascript:alert(1)"
                source.write_text(json.dumps(value), encoding="utf-8")
                with self.assertRaises(ValueError):
                    builder.build(root / "preview")
        finally:
            builder.ROOT = original

    def test_modified_snapshot_requires_reimport(self):
        original = builder.ROOT
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / 'site'
                shutil.copytree(original, root, ignore=shutil.ignore_patterns('.git', '__pycache__', 'build'))
                builder.ROOT = root
                source = root / 'publications/ProjectBench/.web/content/es/overview.md'
                source.write_text('# Contenido modificado sin importar\n', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'vuelve a importarla'):
                    builder.build(root / 'preview')
                self.assertFalse((root / 'preview').exists())
        finally:
            builder.ROOT = original

    def test_source_hash_ignores_checkout_line_endings(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'overview.md'
            path.write_bytes(b'# ProjectBench\n\nTexto\n')
            expected = builder.source_hash(path)
            path.write_bytes(b'# ProjectBench\r\n\r\nTexto\r\n')
            self.assertEqual(expected, builder.source_hash(path))

    def test_projectbench_identity_and_full_locale_routes(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)
            paths=builder.build(output)
            listing=(output/'projects.html').read_text(encoding='utf-8')
            self.assertIn('projectbench-visual',listing)
            self.assertIn('ProjectBench/assets/icon.svg',listing)
            self.assertNotIn('project-visual git-visual"><div class="terminal-mini">ProjectBench',listing)
            for locale in ['es','en','ca','fr']:
                prefix='ProjectBench/' + ('' if locale=='es' else locale+'/')
                for filename in ['index.html','specs.html','info.html']:
                    with self.subTest(locale=locale,page=filename):
                        self.assertIn(prefix+filename,paths)
                        page=(output/prefix/filename).read_text(encoding='utf-8')
                        self.assertIn(f'<html lang="{locale}">',page)
                        self.assertIn(f'data-content-locale="{locale}"',page)
                        self.assertIn('bench-hero',page)
                        self.assertNotIn('{{',page)
                        self.assertIn('ProjectBench/assets/icon.svg',page)


if __name__ == "__main__":
    unittest.main()
