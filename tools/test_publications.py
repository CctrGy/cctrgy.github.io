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
            listing = (output / "projects.html").read_text(encoding="utf-8")
            for slug in ("lanctl", "gitdroid", "PortWaver", "ProjectBench"):
                self.assertIn('href="' + slug + '/"', listing)
            self.assertEqual(listing.count('href="ProjectBench/"'), 1)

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


if __name__ == "__main__":
    unittest.main()
