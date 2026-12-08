"""Create a candidate without overwriting any existing project."""
from __future__ import annotations
import argparse
from datetime import date
import shutil
from common import ROOT, valid_slug, write_json

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('id');ap.add_argument('--title',required=True)
    ap.add_argument('--title-en',help='English title; omit to keep an explicitly untranslated draft')
    args=ap.parse_args()
    if not valid_slug(args.id):ap.error('use lowercase letters, digits and single hyphens')
    path=ROOT/'incoming'/args.id
    if path.exists() or (ROOT/'projects'/args.id).exists():ap.error('this id already exists')
    license_path=ROOT/'LICENSE'
    if not license_path.is_file():ap.error('collection LICENSE is missing; restore the complete AGPL-3.0 text before creating a project')
    if 'GNU AFFERO GENERAL PUBLIC LICENSE' not in license_path.read_text(encoding='utf-8'):
        ap.error('collection LICENSE does not contain the expected AGPL text')
    title=args.title.replace('\r',' ').replace('\n',' ').strip()
    title_en=(args.title_en or '').replace('\r',' ').replace('\n',' ').strip()
    if not title:ap.error('--title must not be empty')
    if args.title_en is not None and not title_en:ap.error('--title-en must not be empty when supplied')
    for sub in ('src','tests','results','verification'): (path/sub).mkdir(parents=True,exist_ok=True)
    readme=f'''# {title}

[English draft](README_EN.md) | [Agape Logos](https://www.agapelogos.pl)

Status: kandydat do kolekcji. Ten szablon nie deklaruje uzyskanego wyniku.

## Opis projektu

SZABLON DO UZUPEŁNIENIA: napisz około 200 słów o pytaniu, metodzie, rzeczywistym
wyniku i jego ograniczeniach. Wypełnij także description_pl w PROJECT.json.
Wersja angielska wymaga osobnego opisu; nie zakładaj, że tytuł jest tłumaczeniem.

## Pytanie badawcze

Opisz jeden problem i mierzoną wielkość.

## Model i założenia

Podaj stan, działanie, pamięć, obserwatora, jednostki oraz warunki brzegowe.

## Uruchomienie

Wstaw prawdziwy kod do src/ oraz co najmniej jedną komendę do PROJECT.json.
Uzupełnij requirements.txt. Nie wpisuj wyniku PASS przed wykonaniem próby.

## Wynik i kontrola

Zapisz dane wejściowe, seed, baseline, test niezależny od wyboru modelu
oraz przypadek, w którym interpretacja powinna przestać działać.
Oddziel stare wyniki od nowego uruchomienia.

## Ograniczenia i następny krok

Wskaż założenia, znane błędy i brakujący test.

## Pochodzenie i licencje

Nowy kod autorski jest udostępniany na GNU AGPL w wersji 3 lub dowolnej późniejszej
(AGPL-3.0-or-later). Pełny tekst znajduje się w LICENSE, a zakres w LICENSE_NOTICE.md.
Materiały osób trzecich zachowują własne warunki: uzupełnij THIRD_PARTY_NOTICES.md.
Uzupełnij PROVENANCE.json i zachowaj wymagane atrybucje kodu oraz danych.
Nie dodawaj prywatnych rozmów ani kluczy dostępu.
'''
    (path/'README.md').write_text(readme,encoding='utf-8')
    (path/'README_PL.md').write_text(readme,encoding='utf-8')
    readme_en=f'''# {title_en or 'Project description - English draft'}

[Polski](README_PL.md) | [Agape Logos](https://www.agapelogos.pl)

Status: collection candidate. This is a draft template, not a reported result.
Polish working title: {title}
{'English title supplied by the contributor.' if title_en else 'The English title has not been supplied; complete title_en in PROJECT.json.'}

## Project description

TEMPLATE TO COMPLETE: write about 200 words covering the question, method,
actual findings, and limitations. Complete description_en and summary_en in
PROJECT.json. This template does not translate or validate any research result.

## Research question

State one problem and an observable quantity.

## Model and assumptions

Define states, actions, memory, observer, units, and boundary conditions.

## Reproduction

Add working code to src/ and at least one command to PROJECT.json.
Complete requirements.txt. Do not mark verification as passed before running it.

## Results and controls

Record inputs, seed, baseline, an evaluation set excluded from model selection,
and a negative control or counterexample. Distinguish archived results from new runs.

## Limitations and next test

List assumptions, known errors, and the next informative test.

## Provenance and licensing

New original code is released under GNU AGPL version 3 or any later version
(AGPL-3.0-or-later). LICENSE contains the full terms; LICENSE_NOTICE.md states the scope.
Third-party code and data retain their own terms and required attributions.
Complete THIRD_PARTY_NOTICES.md and PROVENANCE.json before adding such material.
Do not include private conversations or access credentials.
'''
    (path/'README_EN.md').write_text(readme_en,encoding='utf-8')
    shutil.copyfile(license_path,path/'LICENSE')
    (path/'LICENSE_NOTICE.md').write_text(f'''# Zakres licencji / License scope

Copyright (C) {date.today().year} Agape Logos - https://www.agapelogos.pl

SPDX-License-Identifier: AGPL-3.0-or-later

Nowy kod autorski tego projektu jest wolnym oprogramowaniem: możesz go rozpowszechniać
i zmieniać na warunkach GNU Affero General Public License, wersji 3 lub dowolnej
późniejszej, opublikowanej przez Free Software Foundation. Oprogramowanie jest
udostępniane bez gwarancji; pełny tekst warunków znajduje się w LICENSE.

New original code in this project is free software: you can redistribute it and/or
modify it under the GNU Affero General Public License as published by the Free
Software Foundation, either version 3 of the License, or any later version.
It is distributed WITHOUT ANY WARRANTY; see LICENSE for the complete terms.

Materiały osób trzecich zachowują własne licencje i wymagane oznaczenia.
Third-party material retains its own licenses and required notices.
See THIRD_PARTY_NOTICES.md before adding external code or data.
''',encoding='utf-8')
    (path/'THIRD_PARTY_NOTICES.md').write_text('''# Materiały zewnętrzne / Third-party material

Szablon nie zawiera danych ani kodu osób trzecich. Przed ich dodaniem wpisz źródło,
wersję, ścieżki, tekst licencji i wymagane atrybucje. Licencja nowego kodu autorskiego
nie zmienia warunków zewnętrznych danych, tekstów, obrazów ani zależności.

This template includes no third-party code or data. Before adding any, record the
source, version, paths, license text, and required attribution. The license of new
original code does not change the terms of external data, text, images, or dependencies.
''',encoding='utf-8')
    (path/'requirements.txt').write_text('# Dependencies for this project. Empty until specified.\n',encoding='utf-8')
    (path/'verification'/'NOT_RUN.md').write_text('Nie wykonano jeszcze weryfikacji.\n',encoding='utf-8')
    write_json(path/'PROJECT.json',{'schema_version':'1.0','id':args.id,'title':title,'title_en':title_en,
       'homepage':'https://www.agapelogos.pl',
       'summary':'SZABLON: uzupełnij opis rzeczywistego wkładu.',
       'summary_en':'DRAFT TEMPLATE: describe the actual contribution.',
       'description_pl':'SZABLON DO UZUPEŁNIENIA: około 200 słów o pytaniu, metodzie, wyniku i ograniczeniach.',
       'description_en':'TEMPLATE TO COMPLETE: about 200 words on the question, method, findings, and limitations.',
       'description_status':'template','category':'research_prototype',
       'versions':['0.1.0'],'strengths':[],'limitations':['Kandydat; brak zapisanej weryfikacji.'],
       'next_step':'Zdefiniować i wykonać test z kontrolą.','requirements':'requirements.txt',
       'entrypoints':[],'verification':{'date':date.today().isoformat(),'status':'not_run',
        'details':'Nowy szablon; bez wykonanych eksperymentów.','report':'verification/NOT_RUN.md'},
       'license':'AGPL-3.0-or-later dla nowego kodu autorskiego; odrębne warunki materiałów zewnętrznych w THIRD_PARTY_NOTICES.md.',
       'license_spdx':'AGPL-3.0-or-later','sources':[],'claims':[]})
    write_json(path/'PROVENANCE.json',{'source_files':[],'changes':[],
       'note':'Uzupełnij źródła, daty, hashe i rzeczywiste zmiany.'})
    print(path.relative_to(ROOT))
    print('After completing the package: python tools/promote_project.py '+args.id)

if __name__=='__main__':main()
