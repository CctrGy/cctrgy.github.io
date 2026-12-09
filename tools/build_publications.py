"""Genera el piloto desde fuentes seleccionadas; nunca publica ni borra archivos manuales."""
from pathlib import Path
from html import escape as h
from urllib.parse import urlsplit, unquote
import argparse
import hashlib
import json
import re

from jsonschema import Draft202012Validator, FormatChecker
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]


def source_hash(path):
    data = path.read_bytes()
    if path.suffix in {'.md', '.json'}:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def inside(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or path.is_symlink():
        raise ValueError("La ruta sale de las fuentes públicas: " + relative)
    if not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Recurso ausente o demasiado grande: " + relative)
    return path


def build(output):
    source = ROOT / "publications/ProjectBench/.web"
    value = json.loads(inside(source, "publication.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "tools/publication.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
    if value["project_id"] != "1ef3736d-9a9d-4eaa-80b3-10607fc1934b":
        raise ValueError("La identidad del piloto no coincide con el catálogo.")
    def check_urls(node):
        if isinstance(node, dict):
            for key, item in node.items():
                if (key.endswith("_url") or key in {"url", "issues", "discussions"}) and item is not None:
                    parsed = urlsplit(item)
                    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
                        raise ValueError("El enlace debe usar HTTP o HTTPS.")
                check_urls(item)
        elif isinstance(node, list):
            for item in node:
                check_urls(item)
    check_urls(value)
    provenance = json.loads((ROOT / 'publications/ProjectBench/source.json').read_text(encoding='utf-8'))
    if (provenance.get('format') != 'victordev.source' or provenance.get('schema') != 1
            or provenance.get('project_id') != value['project_id']
            or provenance.get('repository') != value['repository_url']
            or provenance.get('status') != 'git-verified'
            or not re.fullmatch(r'[0-9a-f]{40}', provenance.get('commit', ''))):
        raise ValueError('La procedencia de las fuentes públicas es inválida.')
    required = {'publication.json', 'README.md'}
    for content in value['locales'].values():
        required.update(content[k] for k in ('overview', 'specs', 'installation'))
    required.update(s['path'] for s in value['assets']['screenshots'])
    if value['assets']['icon']:
        required.add(value['assets']['icon'])
    if set(provenance['files']) != required:
        raise ValueError('El inventario de fuentes no coincide con el contrato.')
    for relative, expected in provenance['files'].items():
        if source_hash(inside(source, relative)) != expected:
            raise ValueError('La fuente ha cambiado; vuelve a importarla desde Git: ' + relative)
    slug = value["slug"]
    default = value["default_locale"]
    if default not in value["locales"]:
        raise ValueError("Falta el idioma de respaldo.")
    outputs = {}
    assets = [s["path"] for s in value["assets"]["screenshots"]]
    if value["assets"]["icon"]:
        assets.append(value["assets"]["icon"])
    for asset in assets:
        if not asset.startswith("assets/"):
            raise ValueError("Recurso fuera de assets/.")
        outputs[slug + "/" + asset] = inside(source, asset).read_bytes()
    header = (ROOT / "tools/templates/projectbench.html").read_text(encoding="utf-8")
    ui_all = json.loads((ROOT / "tools/publication_ui.json").read_text(encoding="utf-8"))
    targets = {}
    for locale, content in value["locales"].items():
        prefix = slug + ("" if locale == default else "/" + locale)
        for key, filename in (("overview", "index.html"), ("specs", "specs.html"), ("installation", "info.html")):
            targets[content[key]] = prefix + "/" + filename
    for locale, content in value["locales"].items():
        prefix = slug + ("" if locale == default else "/" + locale)
        for key, filename, title in (("overview", "index.html", "Resumen"), ("specs", "specs.html", "Especificaciones"), ("installation", "info.html", "Ficha e instalación")):
            relative = content[key]
            if not relative.startswith("content/") or not relative.endswith(".md"):
                raise ValueError("Texto fuera de content/ o sin extensión Markdown.")
            md = MarkdownIt("commonmark", {"html": False})
            tokens = md.parse(inside(source, relative).read_text(encoding="utf-8"))
            for block in tokens:
                if block.type in {"heading_open", "heading_close"}:
                    block.tag = "h" + str(min(6, int(block.tag[1:]) + 1))
                for token in block.children or []:
                    attr = "href" if token.type == "link_open" else "src" if token.type == "image" else None
                    if not attr:
                        continue
                    url = token.attrGet(attr)
                    parsed = urlsplit(url)
                    if parsed.scheme or parsed.netloc or not parsed.path:
                        continue
                    destination = (source / Path(relative).parent / unquote(parsed.path)).resolve()
                    if not destination.is_relative_to(source.resolve()):
                        raise ValueError("Enlace Markdown fuera de .web: " + url)
                    local = destination.relative_to(source.resolve()).as_posix()
                    target = targets.get(local) or (slug + "/" + local if local in assets else None)
                    if not target:
                        raise ValueError("Enlace local sin destino declarado: " + url)
                    token.attrSet(attr, target + ("#" + parsed.fragment if parsed.fragment else ""))
            if tokens and tokens[0].type == 'heading_open' and tokens[1].content == value['name']:
                tokens = tokens[3:]
            body = md.renderer.render(tokens, md.options, {})
            ui = ui_all[locale]
            title = ui[key]
            nav = ''.join(f'<a href="{h(prefix + "/" + f)}"' + (' aria-current="page"' if filename == f else '') + f'>{h(ui[k])}</a>' for k, f in [('overview','index.html'),('specs','specs.html'),('installation','info.html')])
            routes = {loc: slug + ('' if loc == default else '/' + loc) + '/' + filename for loc in value['locales']}
            languages = ' '.join(f'<a href="{h(routes[loc])}" lang="{h(loc)}"' + (' aria-current="true"' if loc == locale else '') + f'>{h(loc.upper())}</a>' for loc in value['locales'])
            facts = '<div class="case-meta">' + ''.join(f'<div><span>{h(label)}</span><b>{h(str(text))}</b></div>' for label, text in [(ui['maturityLabel'],ui['state']),(ui['licenseLabel'],value['license'] or ui['license']),(ui['platformLabel'],' · '.join(value['platforms']))]) + '</div>'
            links = f'<a class="button button-primary" href="{h(value["repository_url"])}">{h(ui["source"])}</a>' if value['repository_url'] else ''
            release = value['distribution']['selected_release']
            if release:
                links += '<p>' + h(release['tag']) + '</p>'
                for asset in release['assets']:
                    links += f'<a class="button button-primary" href="{h(asset["url"])}">{h(asset["name"])}</a>'
            else:
                links += '<p>' + h(ui['noRelease']) + '</p>'
            html = header.replace('{{base}}', '../' if locale == default else '../../')
            replacements = {**{k:h(v) for k,v in ui.items()},'name':h(value['name']),'summary':h(content['summary']),'locale':h(locale),'title':h(title),'navigation':nav,'languages':languages,'facts':facts,'body':body,'links':links,'locale_routes':h(json.dumps(routes)),'icon_url':h(slug + '/' + value['assets']['icon']),'page_heading':'' if key=='overview' else '<p class="bench-page-heading">'+h(title)+'</p>'}
            for name, text in replacements.items():
                html = html.replace('{{' + name + '}}', text)
            outputs[prefix + "/" + filename] = html.encode()
    catalogue = {"project_id": value["project_id"], "slug": slug, "name": value["name"],
                 "summary": value["locales"][default]["summary"], "repository_url": value["repository_url"],
                 "channels": value["channels"], "technologies": value["technologies"],
                 "placement": {"featured": False, "fair": False},
                 "source": {"repository": provenance['repository'], "commit": provenance['commit'], "status": provenance['status'],
                            "manifest_sha256": source_hash(inside(source, "publication.json"))}}
    outputs["publications/catalog.json"] = (json.dumps({value["project_id"]: catalogue}, ensure_ascii=False, indent=2) + "\n").encode()
    projects = (ROOT / "tools/templates/projects.html").read_text(encoding="utf-8")
    summaries = {loc:c['summary'] for loc,c in value['locales'].items()}
    text_attr = lambda data: 'data-publication-texts="' + h(json.dumps(data,ensure_ascii=False)) + '"'
    card = f'<a class="project-row reverse" data-project-content lang="{h(default)}" href="{h(slug)}/"><div class="project-visual projectbench-visual"><img class="projectbench-mark" src="{h(slug + "/" + value["assets"]["icon"])}" alt="Icono de ProjectBench" width="256" height="256"></div><div class="project-info"><span {text_attr({loc:u["cardLabel"] for loc,u in ui_all.items()})}>{h(ui_all[default]["cardLabel"])}</span><h2>{h(value["name"])}</h2><p {text_attr(summaries)}>{h(catalogue["summary"])}</p><div class="chips">' + ''.join(f'<b>{h(t)}</b>' for t in value['technologies']) + '</div><strong '+text_attr({loc:u['view'] for loc,u in ui_all.items()})+'>'+h(ui_all[default]['view'])+'</strong></div></a>'
    outputs['projects.html'] = projects.replace('{{publication-card}}', card).encode()
    contact = (ROOT / 'tools/templates/contact.html').read_text(encoding='utf-8')
    channel_links = ''
    for key, label in [('issues', 'Incidencias y propuestas'), ('discussions', 'Conversaciones')]:
        if value['channels'][key]:
            channel_links += f'<a href="{h(value["channels"][key])}" target="_blank" rel="noreferrer"><span {text_attr({loc:u[key] for loc,u in ui_all.items()})}>{h(label)}</span><b {text_attr({loc:u["open"] for loc,u in ui_all.items()})}>Abrir en GitHub</b></a>'
    if value['repository_url']:
        channel_links += f'<a href="{h(value["repository_url"])}" target="_blank" rel="noreferrer"><span {text_attr({loc:u["codeDocs"] for loc,u in ui_all.items()})}>Código y documentación</span><b {text_attr({loc:u["repository"] for loc,u in ui_all.items()})}>Repositorio</b></a>'
    channel_card = f'<article class="docs-card" data-project-content data-project-id="{h(value["project_id"])}" lang="{h(default)}"><h2>{h(value["name"])}</h2><div class="channel-list">{channel_links}</div></article>'
    if contact.count('{{publication-channel}}') != 1:
        raise ValueError('Falta el punto de inserción de canales.')
    outputs['contact.html'] = contact.replace('{{publication-channel}}', channel_card).encode()
    outputs['publications/generated-files.json'] = (json.dumps(sorted([*outputs, 'publications/generated-files.json']), indent=2) + "\n").encode()
    for relative, content in sorted(outputs.items()):
        path = (output / relative).resolve()
        if not path.is_relative_to(output.resolve()):
            raise ValueError("Destino fuera del directorio de salida.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return sorted(outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/preview")
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
