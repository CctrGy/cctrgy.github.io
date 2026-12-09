"""Genera el piloto desde fuentes seleccionadas; nunca publica ni borra archivos manuales."""
from pathlib import Path
from html import escape as h
from urllib.parse import urlsplit, unquote
import argparse
import hashlib
import json

from jsonschema import Draft202012Validator, FormatChecker
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]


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
    header = (ROOT / "tools/templates/project.html").read_text(encoding="utf-8")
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
            body = md.renderer.render(tokens, md.options, {})
            nav = "".join(f'<a href="{h(prefix + "/" + f)}"' + (' aria-current="page"' if filename == f else '') + f'>{label}</a>'
                          for f, label in (("index.html", "Resumen"), ("specs.html", "Especificaciones"), ("info.html", "Ficha e instalación")))
            languages = " · ".join(f'<a href="{h(slug + ("" if loc == default else "/" + loc) + "/" + filename)}" lang="{h(loc)}">{h(loc.upper())}</a>' for loc in value["locales"])
            facts = '<div class="case-meta">' + "".join(f'<div><span>{label}</span><b>{h(str(text))}</b></div>' for label, text in (
                ("Madurez pública", {"unspecified": "Sin definir", "development": "En desarrollo", "beta": "Beta", "stable": "Estable"}[value["maturity"]]), ("Licencia", value["license"] or "Sin definir"), ("Plataformas", " · ".join(value["platforms"])))) + '</div>'
            links = ''
            if value["repository_url"]:
                links += f'<a class="button button-primary" href="{h(value["repository_url"])}">Código fuente ↗</a>'
            release = value["distribution"]["selected_release"]
            if release:
                links += f'<p>Entrega declarada: {h(release["tag"])}' + (' · Preliminar' if release['prerelease'] else '') + '</p>'
                for asset in release["assets"]:
                    links += f'<a class="button button-primary" href="{h(asset["url"])}">Descargar {h(asset["name"])}</a>'
            else:
                links += '<p>Sin entrega pública seleccionada. No hay un instalador disponible en esta página.</p>'
            html = header.replace("{{base}}", "../" if locale == default else "../../")
            for name, text in {"name": h(value["name"]), "summary": h(content["summary"]), "locale": h(locale), "title": h(title), "navigation": nav, "languages": languages, "facts": facts, "body": body, "links": links}.items():
                html = html.replace("{{" + name + "}}", text)
            outputs[prefix + "/" + filename] = html.encode()
    catalogue = {"project_id": value["project_id"], "slug": slug, "name": value["name"],
                 "summary": value["locales"][default]["summary"], "repository_url": value["repository_url"],
                 "channels": value["channels"], "technologies": value["technologies"],
                 "placement": {"featured": False, "fair": False},
                 "source": {"repository": None, "commit": None, "status": "local-unversioned-draft",
                            "manifest_sha256": hashlib.sha256(inside(source, "publication.json").read_bytes()).hexdigest()}}
    outputs["publications/catalog.json"] = (json.dumps({value["project_id"]: catalogue}, ensure_ascii=False, indent=2) + "\n").encode()
    projects = (ROOT / "tools/templates/projects.html").read_text(encoding="utf-8")
    card = f'<a class="project-row reverse" data-project-content lang="{h(default)}" href="{h(slug)}/"><div class="project-visual git-visual"><div class="terminal-mini">ProjectBench<br><span>Proyectos · Partes · Materiales</span><br>Python · SQLite</div></div><div class="project-info"><span>04 · Taller local · En desarrollo</span><h2>{h(value["name"])}</h2><p>{h(catalogue["summary"])}</p><div class="chips">' + ''.join(f'<b>{h(t)}</b>' for t in value['technologies']) + '</div><strong>Ver proyecto ↗</strong></div></a>'
    outputs['projects.html'] = projects.replace('{{publication-card}}', card).encode()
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
