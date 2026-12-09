"""Validate selected local project sources and build a separate review preview.

No network fetch, Git write, deployment or modification of the source website.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote

from bs4 import BeautifulSoup
from jsonschema import Draft202012Validator, FormatChecker
from markdown_it import MarkdownIt

SITE = Path(__file__).resolve().parents[1]
SCHEMA = SITE / 'schemas/publication.schema.json'
LOCALE_NAMES = {'es': 'Español', 'en': 'English', 'ca': 'Català', 'fr': 'Français'}


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Clave JSON duplicada: {key}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True, encoding='utf-8').strip()


def public_file(root, relative):
    if not isinstance(relative, str) or not relative or re.search(r'[\\:%?#]', relative):
        raise ValueError(f'Ruta pública no válida: {relative!r}')
    parts = PurePosixPath(relative)
    if parts.is_absolute() or '..' in parts.parts:
        raise ValueError(f'Ruta fuera de .web/: {relative}')
    resolved = (root / relative).resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ValueError(f'Recurso fuera de .web/ o no es archivo: {relative}')
    if resolved.stat().st_size > 20 * 1024 * 1024:
        raise ValueError(f'Recurso excesivo: {relative}')
    return resolved


def validate(source):
    root = source / '.web'
    if root.is_symlink():
        raise ValueError('.web/ no puede ser un enlace simbólico')
    manifest_path = public_file(root, 'publication.json')
    manifest = read_json(manifest_path)
    if manifest.get('schema') != 1:
        raise ValueError(f'Versión de esquema no admitida: {manifest.get("schema")}')
    schema = read_json(SCHEMA)
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest), key=lambda e: str(list(e.path)))
    if errors:
        raise ValueError('\n'.join(f'{"/".join(map(str,e.path))}: {e.message}' for e in errors))
    if manifest['default_locale'] not in manifest['locales']:
        raise ValueError('default_locale no está declarado en locales')
    expected = f'https://cctrgy.github.io/{manifest["slug"]}/'
    if manifest['website_url'] != expected:
        raise ValueError(f'website_url debe conservar la ruta pública: {expected}')
    identity = source / '.project/projectbench.json'
    if identity.exists() and read_json(identity).get('id') != manifest['project_id']:
        raise ValueError('La identidad de ProjectBench y project_id no coinciden')
    refs = {'publication.json'}
    for locale, content in manifest['locales'].items():
        for key in ('overview', 'specs', 'installation'):
            ref = content[key]
            if not ref.startswith(f'content/{locale}/') or not ref.endswith('.md'):
                raise ValueError(f'Contenido fuera de su idioma: {ref}')
            file = public_file(root, ref)
            if not file.read_text(encoding='utf-8').strip():
                raise ValueError(f'Contenido vacío: {ref}')
            refs.add(ref)
    if manifest['assets']['icon']:
        refs.add(manifest['assets']['icon'])
    for shot in manifest['assets']['screenshots']:
        if not shot.get('decorative', False) and not shot['alt'].strip():
            raise ValueError('Una captura informativa necesita texto alternativo')
        refs.add(shot['path'])
    for ref in list(refs):
        public_file(root, ref)
        if ref not in {'publication.json'} and not ref.endswith('.md') and not ref.startswith('assets/'):
            raise ValueError(f'Recurso fuera de assets/: {ref}')
    return manifest, refs


def route(manifest, locale, page):
    prefix = manifest['slug'] + '/'
    if locale != manifest['default_locale']:
        prefix += locale + '/'
    return prefix + page


def markdown(manifest, root, locale, key, refs):
    ref = manifest['locales'][locale][key]
    md = MarkdownIt('commonmark', {'html': False})
    tokens = md.parse(public_file(root, ref).read_text(encoding='utf-8'))
    targets = {}
    for language, content in manifest['locales'].items():
        for kind, filename in [('overview', 'index.html'), ('specs', 'specs.html'), ('installation', 'info.html')]:
            targets[content[kind]] = route(manifest, language, filename)
    def visit(items):
        for token in items:
            if token.type in ('link_open', 'image'):
                attr = 'src' if token.type == 'image' else 'href'
                original = token.attrGet(attr) or ''
                parsed = urlsplit(original)
                if parsed.scheme:
                    if parsed.scheme != 'https':
                        raise ValueError(f'Enlace externo no admitido: {original}')
                elif parsed.netloc or parsed.path.startswith('/') or re.search(r'[\\:%]', parsed.path):
                    raise ValueError(f'Enlace local no admitido: {original}')
                elif parsed.path:
                    candidate = (root / PurePosixPath(ref).parent / unquote(parsed.path)).resolve(strict=True)
                    if not candidate.is_relative_to(root.resolve()):
                        raise ValueError(f'Enlace Markdown fuera de .web/: {original}')
                    relative = candidate.relative_to(root.resolve()).as_posix()
                    public_file(root, relative)
                    if relative in targets:
                        if token.type == 'image':
                            raise ValueError('Una imagen no puede apuntar a Markdown')
                        destination = targets[relative]
                    elif relative.startswith('assets/'):
                        refs.add(relative)
                        destination = f'{manifest["slug"]}/' + relative
                    else:
                        raise ValueError(f'Enlace sin destino público declarado: {original}')
                    token.attrSet(attr, destination + ('#' + parsed.fragment if parsed.fragment else ''))
                elif parsed.fragment:
                    # <base> requires a page path before an in-page anchor.
                    token.attrSet(attr, route(manifest, locale, {'overview':'index.html','specs':'specs.html','installation':'info.html'}[key]) + '#' + parsed.fragment)
            if token.children:
                visit(token.children)
    visit(tokens)
    result = md.renderer.render(tokens, md.options, {})
    soup = BeautifulSoup(result, 'html.parser')
    for heading in soup.find_all(re.compile('^h[1-6]$')):
        level = int(heading.name[1])
        heading.name = 'h' + str(min(6, level + 1))
        label = heading.get_text(' ', strip=True).lower()
        heading['id'] = re.sub(r'[^\w-]+', '-', label).strip('-')
    return str(soup)


def page(manifest, locale, filename, content):
    esc = lambda value: html.escape(str(value), quote=True)
    titles = {'index.html': manifest['name'], 'specs.html': 'Especificaciones', 'info.html': 'Ficha rápida', 'download.html': 'Descargar'}
    current = route(manifest, locale, filename)
    nav = ''.join(f'<a href="{route(manifest,locale,file)}"' + (' aria-current="page"' if filename == file else '') + f'>{label}</a>' for file,label in [('index.html','Resumen'),('specs.html','Especificaciones'),('info.html','Ficha rápida')] + ([('download.html','Descargar')] if manifest['distribution']['selected_release'] else []))
    options = ''
    for requested in sorted(set(LOCALE_NAMES) | set(manifest['locales'])):
        effective = requested if requested in manifest['locales'] else manifest['default_locale']
        fallback = '' if requested == effective else f' · respaldo {LOCALE_NAMES.get(effective,effective)}'
        options += f'<option value="{esc(route(manifest,effective,filename))}"' + (' selected' if requested == locale else '') + f'>{esc(LOCALE_NAMES.get(requested,requested)+fallback)}</option>'
    base = '../' if locale == manifest['default_locale'] else '../../'
    icon = manifest['assets']['icon']
    icon_html = f'<img class="publication-icon" src="{esc(manifest["slug"]+"/"+icon)}" alt="Icono de {esc(manifest["name"])}">' if icon else ''
    return f'''<!doctype html>
<!-- Generado desde .web/: editar las fuentes, no esta salida. -->
<html lang="{esc(locale)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="{base}"><meta name="description" content="{esc(manifest['locales'][locale]['summary'])}"><title>{esc(titles[filename])} — Victor.dev</title><link rel="stylesheet" href="theme/theme.css"><link rel="stylesheet" href="theme/publication.css"><script src="theme/publication.js" defer></script></head><body>
<header class="site-header"><a class="brand" href="./"><span class="brand-mark">V</span><span>Victor.dev</span></a><button type="button" class="menu-button" aria-expanded="false" aria-controls="main-nav"><span class="sr-only">Abrir menú</span><span></span><span></span><span></span></button><nav class="main-nav" id="main-nav"><a href="./">Inicio</a><a href="projects.html" aria-current="page">Proyectos</a><a href="contact.html">Canales</a><label>Idioma <select class="publication-language" aria-label="Idioma del proyecto">{options}</select></label></nav></header>
<main class="docs-page"><header>{icon_html}<p class="eyebrow">{esc(manifest['name'])}</p><h1>{esc(titles[filename])}</h1><p class="lead">{esc(manifest['locales'][locale]['summary'])}</p><p class="publication-locale">Idioma del contenido: {esc(LOCALE_NAMES.get(locale,locale))}. Los idiomas sin traducción usan el idioma de respaldo.</p><nav class="project-subnav">{nav}</nav></header><article class="docs-card publication-content">{content}</article></main>
<footer class="site-footer"><a class="brand" href="./"><span class="brand-mark">V</span><span>Victor.dev</span></a><div><a href="{esc(manifest['repository_url'])}">Repositorio</a><a href="contact.html">Canales</a></div></footer></body></html>'''


def build(source, output, allow_working_tree=False):
    source = source.resolve()
    output = output.resolve()
    if output == SITE or SITE.is_relative_to(output) or source.is_relative_to(output) or output.is_relative_to(source):
        raise ValueError('La salida debe ser independiente del repositorio del proyecto y no puede contener la web fuente')
    if output.exists() and any(output.iterdir()):
        raise ValueError('La salida debe estar vacía; no se sustituyen archivos manuales')
    manifest, refs = validate(source)
    origin = git(source, 'remote', 'get-url', 'origin').removesuffix('.git').rstrip('/')
    if origin != manifest['repository_url'].rstrip('/'):
        raise ValueError('El repositorio de origen no coincide con repository_url')
    dirty = bool(git(source, 'status', '--porcelain', '--untracked-files=all', '--', '.web', '.project'))
    if dirty and not allow_working_tree:
        raise ValueError('Fuentes sin confirmar en Git. Para previsualizar borradores usa --allow-working-tree')
    entries = read_json(SITE / 'catalog/projects.json')['projects']
    ids = [entry['project_id'] for entry in entries]
    slugs = [entry['slug'] for entry in entries]
    if len(set(ids)) != len(ids) or len(set(slugs)) != len(slugs):
        raise ValueError('Identidad o slug duplicados en el catálogo')
    matches = [entry for entry in entries if entry['project_id'] == manifest['project_id']]
    if len(matches) != 1:
        raise ValueError('El proyecto debe estar incorporado por ID en el catálogo editorial')
    editorial = matches[0]
    selected_ref = editorial.get('source_ref')
    if selected_ref and git(source, 'rev-parse', 'HEAD') != selected_ref and not allow_working_tree:
        raise ValueError('El checkout no corresponde a source_ref del catálogo')
    if any(editorial[key] != manifest[key] for key in ('slug', 'repository_url')):
        raise ValueError('Slug o repositorio discrepante con el catálogo editorial')
    root = source / '.web'
    generated = {}
    for locale in sorted(manifest['locales']):
        generated[route(manifest,locale,'index.html')] = page(manifest,locale,'index.html',markdown(manifest,root,locale,'overview',refs))
        generated[route(manifest,locale,'specs.html')] = page(manifest,locale,'specs.html',markdown(manifest,root,locale,'specs',refs))
        maturity = {'unspecified':'Sin especificar','development':'En desarrollo','beta':'Beta','stable':'Estable'}[manifest['maturity']]
        info = '<h2>Datos del proyecto</h2><dl>' + ''.join(f'<dt>{html.escape(label)}</dt><dd>{html.escape(value)}</dd>' for label,value in [('Madurez',maturity),('Licencia',manifest['license'] or 'No declarada'),('Tecnologías',', '.join(manifest['technologies'])),('Plataformas',', '.join(manifest['platforms']))]) + '</dl>'
        info += markdown(manifest,root,locale,'installation',refs)
        generated[route(manifest,locale,'info.html')] = page(manifest,locale,'info.html',info)
        release = manifest['distribution']['selected_release']
        if release:
            links = '<h2>' + html.escape(release['tag']) + '</h2><p>' + ('Versión preliminar' if release['prerelease'] else 'Versión estable') + '</p><ul>'
            for asset in release['assets']:
                links += f'<li><a href="{html.escape(asset["url"],quote=True)}">{html.escape(asset["name"])}</a></li>'
            links += '</ul>'
            if release['hashes_url']:
                links += f'<p><a href="{html.escape(release["hashes_url"],quote=True)}">Hashes publicados</a></p>'
            generated[route(manifest,locale,'download.html')] = page(manifest,locale,'download.html',links + markdown(manifest,root,locale,'installation',refs))
    # Stage a copy of the current public website. It is never edited in place.
    output.mkdir(parents=True,exist_ok=True)
    for file in sorted(SITE.glob('*.html')):
        shutil.copyfile(file, output / file.name)
    for directory in ('theme','languajes','lanctl','gitdroid','PortWaver','feria'):
        if (SITE / directory).exists():
            shutil.copytree(SITE / directory, output / directory)
    # Shared pilot pages no longer use the text-node replacement script.
    for name in ('publication.css','publication.js'):
        shutil.copyfile(SITE/'theme'/name,output/'theme'/name)
    for relative,text in generated.items():
        dest = output / relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(text,encoding='utf-8')
    for ref in sorted(refs):
        if ref.startswith('assets/'):
            dest = output / manifest['slug'] / ref
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(public_file(root,ref),dest)
    # Update only the pilot's existing catalog and contact elements in the preview.
    summary = manifest['locales'][manifest['default_locale']]['summary']
    for filename in ('projects.html','contact.html'):
        target = output / filename
        soup = BeautifulSoup(target.read_text(encoding='utf-8'),'html.parser')
        if filename == 'projects.html':
            anchor = soup.find('a',href=manifest['slug']+'/')
            if not anchor:
                raise ValueError('El piloto no tiene una entrada reconocible en projects.html')
            anchor.find('h2').string = manifest['name']
            anchor.select_one('.project-info p').string = summary
            chips = anchor.select_one('.chips')
            chips.clear()
            for tech in manifest['technologies']:
                chip=soup.new_tag('b');chip.string=tech;chips.append(chip)
            image=anchor.find('img')
            if image and manifest['assets']['icon']:
                image['src']=manifest['slug']+'/'+manifest['assets']['icon']
            anchor['data-project-id']=manifest['project_id']
        else:
            title=next((heading for heading in soup.find_all('h2') if heading.get_text(strip=True)==manifest['name']),None)
            if not title:
                raise ValueError('El piloto no tiene una tarjeta reconocible en contact.html')
            card=title.parent
            channels=card.select_one('.channel-list');channels.clear()
            for key,label in [('issues','Incidencias y propuestas'),('discussions','Conversaciones')]:
                url=manifest['channels'][key]
                if url:
                    link=soup.new_tag('a',href=url);link.string=label;channels.append(link)
            card['data-project-id']=manifest['project_id']
        target.write_text(str(soup),encoding='utf-8')
    record={'project_id':manifest['project_id'],'repository_url':manifest['repository_url'],'commit':git(source,'rev-parse','HEAD'),'working_tree':dirty,'files':{ref:hashlib.sha256(public_file(root,ref).read_bytes()).hexdigest() for ref in sorted(refs)},'release_data':'declared','link_verification':'not_performed','placement_requested':manifest['placement'],'placement_editorial':{key:editorial[key] for key in ('order','featured','fair')},'generated':sorted(generated),'preview_updates':['projects.html','contact.html'],'manual_preserved':['index.html','feria/index.html','lanctl/','gitdroid/']}
    catalog={'format':'victordev.imported-catalog','schema':1,'projects':[{'project_id':manifest['project_id'],'name':manifest['name'],'slug':manifest['slug'],'summary':summary,'technologies':manifest['technologies'],'channels':manifest['channels'],'placement':record['placement_editorial']}]}
    (output/'catalog').mkdir(exist_ok=True)
    (output/'catalog/projects.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (output/'import-record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--validate-only',action='store_true')
    parser.add_argument('--allow-working-tree',action='store_true')
    args=parser.parse_args()
    try:
        if args.validate_only:
            manifest,_=validate(args.source.resolve())
            print(f'Válido: {manifest["name"]} ({manifest["project_id"]})')
        else:
            if not args.output:
                parser.error('--output es obligatorio para construir')
            record=build(args.source,args.output,args.allow_working_tree)
            print(json.dumps({'project_id':record['project_id'],'generated':record['generated'],'output':str(args.output)},ensure_ascii=False))
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as error:
        parser.exit(1,f'Importación detenida: {error}\n')


if __name__=='__main__':
    main()
