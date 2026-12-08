"""Generate the catalogue from PROJECT.json, or check that it is current."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from common import ROOT, project_paths, project_errors, read_json, files_under

LABELS = {'method':'Metoda / narzędzie', 'research_prototype':'Prototyp badawczy',
          'benchmark':'Benchmark / kontrola', 'hypothesis_lab':'Laboratorium hipotez'}
LABELS_EN = {'method':'Method / tool', 'research_prototype':'Research prototype',
             'benchmark':'Benchmark / control', 'hypothesis_lab':'Hypothesis laboratory'}

def escaped(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')

def generate(root=ROOT):
    root = Path(root)
    entries = []
    for p in project_paths(root):
        errors = project_errors(p)
        if errors:
            raise ValueError(p.name + ': ' + '; '.join(errors))
        d = read_json(p / 'PROJECT.json')
        fs = list(files_under(p))
        entries.append(dict(d, path=f'projects/{p.name}', file_count=len(fs),
                            size_bytes=sum(f.stat().st_size for f in fs)))
    payload = {'schema_version':'1.0', 'collection':'Agape Logos — Research Collection',
               'release':'2026.12.08', 'project_count':len(entries), 'projects':entries}
    text = '# Katalog projektów\n\n'
    text += 'Generowany z `projects/*/PROJECT.json` przez `python tools/catalog.py`. '
    text += 'Status wykonania nie jest oceną nowości ani dowodem prawdziwości wszystkich hipotez.\n\n'
    text += '| Projekt | Rodzaj | Wartość | Weryfikacja |\n| --- | --- | --- | --- |\n'
    for d in entries:
        text += f"| [{escaped(d['title'])}](../projects/{d['id']}/README.md) | {LABELS[d['category']]} | {escaped(d['summary'])} | {escaped(d['verification']['status'])} |\n"
    text += '\n## Granice i następne kroki\n\n'
    for d in entries:
        text += f"### {d['title']}\n\n"
        text += '**Wersje:** ' + ', '.join(map(str,d['versions'])) + '.\n\n'
        text += '**Mocne strony:** ' + ' '.join(d['strengths']) + '\n\n'
        text += '**Ograniczenia:** ' + ' '.join(d['limitations']) + '\n\n'
        text += '**Następny krok:** ' + d['next_step'] + '\n\n'
        text += '**Weryfikacja:** ' + d['verification']['details'] + '\n\n'
    licenses = '# Licencje poszczególnych projektów\n\n'
    licenses += 'Nowy kod autorski tego wydania jest udostępniony na AGPL-3.0-or-later. '
    licenses += 'Zachowano odrębne licencje i wymagane atrybucje wcześniejszych oraz zewnętrznych materiałów. '
    licenses += 'Zakres dla każdego projektu opisuje jego LICENSE_NOTICE.md lub README; '
    licenses += 'dane osób trzecich zachowują własne warunki. Opis w tabeli nie zastępuje tekstów licencji.\n\n'
    licenses += '| Projekt | Stan licencji / atrybucji |\n| --- | --- |\n'
    for d in entries:
        licenses += f"| [{d['id']}](../projects/{d['id']}/README.md) | {escaped(d['license'])} |\n"
    text_en = '# Project catalogue\n\n'
    text_en += 'Generated from `projects/*/PROJECT.json` by `python tools/catalog.py`. '
    text_en += 'Verification status records the declared checks; it is not a novelty assessment '
    text_en += 'or proof of every research claim. Where English metadata is missing, the original '
    text_en += 'title or summary is shown without an implied translation.\n\n'
    text_en += '[Polski](CATALOG.md) | [Agape Logos](https://www.agapelogos.pl)\n\n'
    text_en += '| Project | Type | Scope | Verification |\n| --- | --- | --- | --- |\n'
    for d in entries:
        title_en = d.get('title_en') or d['title']
        summary_en = d.get('summary_en') or d.get('description_en') or d['summary']
        readme = 'README_EN.md' if (root/'projects'/d['id']/'README_EN.md').is_file() else 'README.md'
        text_en += f"| [{escaped(title_en)}](../projects/{d['id']}/{readme}) | {LABELS_EN[d['category']]} | {escaped(summary_en)} | {escaped(d['verification']['status'])} |\n"
    text_en += '\n## Evidence, limits, and next tests\n\n'
    text_en += 'Each linked project description states its scope, reproduction commands, '
    text_en += 'known limitations, and the next informative test. Historical source reports may '
    text_en += 'make broader claims; use the current project description and scientific assessment '
    text_en += 'to interpret those reports. A successful check may reproduce a documented negative result.\n'
    return {'catalog/projects.json':json.dumps(payload, ensure_ascii=False, indent=2)+'\n',
            'docs/CATALOG.md':text, 'docs/CATALOG_EN.md':text_en, 'docs/LICENSE_MATRIX.md':licenses}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    try:
        generated=generate()
    except ValueError as exc:
        ap.exit(1,str(exc)+'\n')
    stale=[]
    for relative, content in generated.items():
        p=ROOT/relative
        if args.check:
            if not p.exists() or p.read_text(encoding='utf-8') != content: stale.append(relative)
        else:
            p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content,encoding='utf-8')
    if stale: ap.exit(1,'Regenerate with python tools/catalog.py: '+', '.join(stale)+'\n')
    print('Catalogue current' if args.check else 'Catalogue generated')

if __name__=='__main__': main()
