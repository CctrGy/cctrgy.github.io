import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('publication', Path(__file__).with_name('import_publication.py'))
publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.web = self.root / '.web'
        (self.web/'content/es').mkdir(parents=True)
        self.manifest = {
            'format':'victordev.publication','schema':1,'project_id':'ffdb9aa0-af14-4b01-9018-7d6fbabb6c39',
            'name':'PortWaver','slug':'PortWaver','repository_url':'https://github.com/CctrGy/PortWaver',
            'website_url':'https://cctrgy.github.io/PortWaver/','maturity':'development','license':None,
            'technologies':['Python'],'platforms':['Windows'],'default_locale':'es',
            'locales':{'es':{'summary':'Una terminal serie.','overview':'content/es/overview.md','specs':'content/es/specs.md','installation':'content/es/installation.md'}},
            'assets':{'icon':None,'screenshots':[]},'channels':{'issues':None,'discussions':None},
            'distribution':{'releases_url':'https://github.com/CctrGy/PortWaver/releases','selected_release':None},
            'placement':{'featured':False,'fair':False}}
        for name in ('overview','specs','installation'):
            (self.web/f'content/es/{name}.md').write_text('# Contenido\n',encoding='utf-8')
        self.save()

    def tearDown(self):
        self.temp.cleanup()

    def save(self):
        (self.web/'publication.json').write_text(json.dumps(self.manifest),encoding='utf-8')

    def test_pilot_shape_and_nulls(self):
        manifest,_ = publication.validate(self.root)
        self.assertIsNone(manifest['license'])
        self.assertEqual(publication.route(manifest,'es','index.html'),'PortWaver/index.html')

    def test_invalid_contracts_stop(self):
        original=copy.deepcopy(self.manifest)
        for field,value in [('schema',2),('unknown','value'),('project_id','not-an-id'),('maturity','paused'),('website_url','https://cctrgy.github.io/portwaver/')]:
            with self.subTest(field=field):
                self.manifest=copy.deepcopy(original);self.manifest[field]=value;self.save()
                with self.assertRaises(ValueError):
                    publication.validate(self.root)

    def test_identity_conflict(self):
        (self.root/'.project').mkdir()
        (self.root/'.project/projectbench.json').write_text('{"id":"different"}')
        with self.assertRaisesRegex(ValueError,'identidad'):
            publication.validate(self.root)

    def test_unavailable_or_empty_locale(self):
        self.manifest['default_locale']='en';self.save()
        with self.assertRaises(ValueError): publication.validate(self.root)
        self.manifest['default_locale']='es';self.save()
        (self.web/'content/es/specs.md').write_text('   ')
        with self.assertRaisesRegex(ValueError,'vacío'): publication.validate(self.root)

    def test_path_escape(self):
        (self.root/'secret.md').write_text('No publicar')
        for path in ('../secret.md','/secret.md','content/es/../../../secret.md','C:\\secret.md'):
            with self.subTest(path=path):
                with self.assertRaises((ValueError,FileNotFoundError)):
                    publication.public_file(self.web,path)

    def test_symlink_escape(self):
        outside=self.root/'outside.md';outside.write_text('No publicar')
        try: (self.web/'escape.md').symlink_to(outside)
        except OSError: self.skipTest('Host sin permiso para crear enlaces simbólicos')
        with self.assertRaises(ValueError): publication.public_file(self.web,'escape.md')

    def test_markdown_links_and_html(self):
        (self.web/'content/es/overview.md').write_text('[Detalle](specs.md)\n\n<script>alert(1)</script>',encoding='utf-8')
        manifest,refs=publication.validate(self.root)
        output=publication.markdown(manifest,self.web,'es','overview',refs)
        self.assertIn('href="PortWaver/specs.html"',output)
        self.assertNotIn('<script>',output)

    def test_markdown_does_not_import_internal_data(self):
        (self.root/'secret.md').write_text('No publicar')
        (self.web/'content/es/overview.md').write_text('[Privado](../../../secret.md)')
        manifest,refs=publication.validate(self.root)
        with self.assertRaises(ValueError): publication.markdown(manifest,self.web,'es','overview',refs)

    def test_missing_translation_has_explicit_fallback(self):
        output=publication.page(self.manifest,'es','info.html','<p>Texto</p>')
        self.assertIn('English · respaldo Español',output)
        self.assertNotIn('PortWaver/en/',output)
        self.assertNotIn('download.html',output)

    def test_release_requires_real_metadata(self):
        self.manifest['distribution']['selected_release']={'tag':'v1.0'};self.save()
        with self.assertRaises(ValueError): publication.validate(self.root)

    def test_output_must_be_separate(self):
        with self.assertRaises(ValueError): publication.build(self.root,self.root/'output',True)


if __name__=='__main__': unittest.main()
