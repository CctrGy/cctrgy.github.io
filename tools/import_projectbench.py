"""Import only reviewed public files from a clean local ProjectBench checkout.

Run the builder afterwards to preview pages. This command never publishes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ID = '1ef3736d-9a9d-4eaa-80b3-10607fc1934b'
REPOSITORY = 'https://github.com/CctrGy/ProjectBench'


def git(source, *args):
    return subprocess.check_output(['git', '-C', str(source), *args], text=True, encoding='utf-8').strip()


def selected_file(web, relative):
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute() or '\\' in relative or ':' in relative or '..' in Path(relative).parts:
        raise ValueError('Ruta pública inválida: ' + str(relative))
    path = (web / relative).resolve(strict=True)
    if not path.is_relative_to(web.resolve()) or not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError('Recurso público fuera de .web/ o inválido: ' + relative)
    return path


def import_sources(source):
    source = source.resolve()
    web = source / '.web'
    if web.is_symlink() or not web.is_dir():
        raise ValueError('.web debe ser una carpeta propia del proyecto')
    if git(source, 'remote', 'get-url', 'origin').removesuffix('.git').rstrip('/') != REPOSITORY:
        raise ValueError('El checkout no procede del repositorio de ProjectBench')
    if git(source, 'status', '--porcelain', '--untracked-files=all', '--', '.web', '.project'):
        raise ValueError('Confirma los cambios públicos antes de importar una revisión')
    value = json.loads(selected_file(web, 'publication.json').read_text(encoding='utf-8'))
    schema = json.loads((ROOT / 'tools/publication.schema.json').read_text(encoding='utf-8'))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
    identity = json.loads((source / '.project/projectbench.json').read_text(encoding='utf-8'))
    if value['project_id'] != EXPECTED_ID or identity['id'] != EXPECTED_ID:
        raise ValueError('Identidad de ProjectBench incorrecta')
    if value['slug'] != 'ProjectBench' or value['repository_url'] != REPOSITORY or value['website_url'] != 'https://cctrgy.github.io/ProjectBench/':
        raise ValueError('Los enlaces o el slug no coinciden con la entrada publicada')
    if value['default_locale'] not in value['locales']:
        raise ValueError('Falta el idioma de respaldo')
    refs = {'README.md', 'publication.json'}
    for locale, contents in value['locales'].items():
        for field in ('overview', 'specs', 'installation'):
            relative = contents[field]
            if not relative.startswith(f'content/{locale}/'):
                raise ValueError('Contenido fuera de su idioma')
            refs.add(relative)
    assets = [shot['path'] for shot in value['assets']['screenshots']]
    if value['assets']['icon']:
        assets.append(value['assets']['icon'])
    if any(not path.startswith('assets/') for path in assets):
        raise ValueError('Recurso fuera de assets/')
    refs.update(assets)
    # Read committed blobs, not checkout-dependent CRLF conversions.
    files = {}
    for path in sorted(refs):
        selected_file(web, path)
        data = subprocess.check_output(['git', '-C', str(source), 'show', 'HEAD:.web/' + path])
        files[path] = data.replace(b'\r\n', b'\n') if path.endswith(('.md', '.json')) else data
    if any(not data.strip() for path, data in files.items() if path.endswith('.md')):
        raise ValueError('Hay contenido vacío')
    destination = ROOT / 'publications/ProjectBench'
    for relative, data in files.items():
        path = destination / '.web' / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    provenance = {
        'format': 'victordev.source', 'schema': 1,
        'project_id': EXPECTED_ID, 'repository': REPOSITORY,
        'commit': git(source, 'rev-parse', 'HEAD'), 'status': 'git-verified',
        'files': {path: hashlib.sha256(data).hexdigest() for path, data in files.items()},
    }
    (destination / 'source.json').write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return provenance


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(import_sources(args.source), ensure_ascii=False, indent=2))
