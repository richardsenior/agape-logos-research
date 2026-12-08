"""Exercise the add/register/run/export workflow in an isolated temporary copy."""
from __future__ import annotations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
from common import ROOT, files_under

def main():
    checks=[]
    with tempfile.TemporaryDirectory(prefix='agape-collection-check-') as temp:
        root=Path(temp)/'repo';root.mkdir()
        shutil.copytree(ROOT/'tools',root/'tools',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/'.gitignore',root/'.gitignore')
        shutil.copy2(ROOT/'LICENSE',root/'LICENSE')
        def run(name,*args,expected=0):
            r=subprocess.run([sys.executable,*args],cwd=root,capture_output=True,text=True)
            if r.returncode != expected:
                raise AssertionError(name+'\n'+r.stdout+'\n'+r.stderr)
            checks.append({'name':name,'passed':True})
        run('reject unsafe project id','tools/new_project.py','../escape','--title','fixture',expected=2)
        run('create bilingual candidate','tools/new_project.py','test-fixture','--title','Przykład narzędziowy','--title-en','Tooling fixture')
        candidate=root/'incoming'/'test-fixture'
        d=json.loads((candidate/'PROJECT.json').read_text(encoding='utf-8'))
        assert d['title_en']=='Tooling fixture'
        assert d['homepage']=='https://www.agapelogos.pl'
        assert d['license_spdx']=='AGPL-3.0-or-later'
        assert d['verification']['status']=='not_run' and d['description_status']=='template'
        assert (candidate/'LICENSE').read_bytes()==(root/'LICENSE').read_bytes()
        assert (candidate/'README.md').read_bytes()==(candidate/'README_PL.md').read_bytes()
        assert 'draft template, not a reported result' in (candidate/'README_EN.md').read_text()
        assert 'Third-party' in (candidate/'THIRD_PARTY_NOTICES.md').read_text()
        checks.append({'name':'candidate license, bilingual templates, and not_run status','passed':True})
        run('reject incomplete candidate','tools/promote_project.py','test-fixture',expected=1)
        assert candidate.exists() and not (root/'projects'/'test-fixture').exists()
        (candidate/'src'/'check.py').write_text("from pathlib import Path\nPath('ran.txt').write_text('OK')\n",encoding='utf-8')
        (candidate/'src'/'blocked.py').write_text("import sys\nprint('External data fixture is intentionally unavailable')\nsys.exit(2)\n",encoding='utf-8')
        (candidate/'verification'/'result.json').write_text('{"scope":"tooling fixture"}\n',encoding='utf-8')
        # Simulate externally acquired data that stays local even after import.
        local_data = candidate/'data'/'local_import.csv'
        local_data.parent.mkdir(parents=True)
        local_data.write_text('private_fixture,1\n',encoding='utf-8')
        extracted = candidate/'source'/'fixture'/'data'/'extracted'/'nested'/'record.txt'
        extracted.parent.mkdir(parents=True)
        extracted.write_text('local extracted fixture\n',encoding='utf-8')
        (candidate/'PUBLICATION_EXCLUDES.json').write_text(json.dumps({
            'excluded_paths':['data/local_import.csv'],
            'excluded_prefixes':['source/fixture/data/extracted/'],
        }),encoding='utf-8')
        d=json.loads((candidate/'PROJECT.json').read_text(encoding='utf-8'))
        d.update(summary='Temporary functional fixture, not a scientific claim.',
          strengths=['Only verifies tooling.'],limitations=['No scientific result.'],
          sources=[{'kind':'original','path':'src','version':'fixture'}],
          claims=[{'statement':'Tooling fixture.','status':'DEFINICJA','evidence':'README.md','limits':'Temporary self-check only.'}],
          entrypoints=[{'name':'quick','command':['python','src/check.py'],'cwd':'.','kind':'smoke','timeout_seconds':20},
                       {'name':'external-data','command':['python','src/blocked.py'],'cwd':'.','kind':'reproduce','timeout_seconds':20,'blocked_exit_codes':[2]}],
          verification={'date':'2026-12-08','status':'passed','details':'Fixture record.','report':'verification/result.json'})
        (candidate/'PROJECT.json').write_text(json.dumps(d),encoding='utf-8')
        run('register complete candidate','tools/promote_project.py','test-fixture')
        assert not candidate.exists()
        run('validate collection','tools/validate_repository.py')
        run('check catalogue','tools/catalog.py','--check')
        assert 'Tooling fixture' in (root/'docs'/'CATALOG_EN.md').read_text()
        assert '../projects/test-fixture/README_EN.md' in (root/'docs'/'CATALOG_EN.md').read_text()
        assert json.loads((root/'catalog'/'projects.json').read_text())['release']=='2026.12.08'
        run('execute declared entrypoint','tools/run_project.py','test-fixture')
        assert (root/'projects'/'test-fixture'/'ran.txt').read_text()=='OK'
        run('retain blocked external data status','tools/run_project.py','test-fixture','--entrypoint','external-data',expected=2)
        blocked_report=json.loads((root/'verification'/'local-runs'/'test-fixture.json').read_text())
        assert blocked_report['status']=='blocked_external_data' and blocked_report['exit_code']==2
        # Restore the fixture byte set before comparing the exported package.
        (root/'projects'/'test-fixture'/'ran.txt').unlink()
        extra=root/'incoming'/'test-extra'
        run('create explicit untranslated draft','tools/new_project.py','test-extra','--title','Drugi przykład')
        extra_template=json.loads((extra/'PROJECT.json').read_text())
        assert not extra_template['title_en']
        assert 'has not been supplied' in (extra/'README_EN.md').read_text()
        shutil.copy2(root/'projects'/'test-fixture'/'src'/'check.py',extra/'src'/'check.py')
        shutil.copy2(root/'projects'/'test-fixture'/'src'/'blocked.py',extra/'src'/'blocked.py')
        shutil.copy2(root/'projects'/'test-fixture'/'verification'/'result.json',extra/'verification'/'result.json')
        extra_data=dict(d,id='test-extra')
        (extra/'PROJECT.json').write_text(json.dumps(extra_data),encoding='utf-8')
        run('register a second original project','tools/promote_project.py','test-extra')
        run('export standalone projects','tools/export_packages.py')
        run('update a single package','tools/export_packages.py','--project','test-fixture')
        run('export with custom destination','tools/export_packages.py','--project','test-fixture','--output',str(root/'custom-export'))
        index=json.loads((root/'dist'/'projects'/'INDEX.json').read_text())
        assert {p['project'] for p in index['projects']}=={'test-fixture','test-extra'}
        with zipfile.ZipFile(root/'dist'/'projects'/'test-fixture.zip') as z:
            assert 'test-fixture/src/check.py' in z.namelist()
            assert z.read('test-fixture/LICENSE')==(root/'LICENSE').read_bytes()
            assert 'test-fixture/README_PL.md' in z.namelist()
            assert 'test-fixture/README_EN.md' in z.namelist()
            assert 'test-fixture/THIRD_PARTY_NOTICES.md' in z.namelist()
            assert z.getinfo('test-fixture/LICENSE').date_time==(2026,12,8,0,0,0)
            assert all(n.startswith('test-fixture/') and '..' not in Path(n).parts for n in z.namelist())
            assert 'test-fixture/data/local_import.csv' not in z.namelist()
            assert not any('/data/extracted/' in name for name in z.namelist())
        with zipfile.ZipFile(root/'custom-export'/'test-fixture.zip') as z:
            assert 'test-fixture/data/local_import.csv' not in z.namelist()
            assert not any('/data/extracted/' in name for name in z.namelist())
        retained = root/'projects'/'test-fixture'
        assert (retained/'data'/'local_import.csv').is_file()
        assert (retained/'source'/'fixture'/'data'/'extracted'/'nested'/'record.txt').is_file()
        assert not any(p.name in {'local_import.csv','record.txt'} for p in files_under(root))
        checks.append({'name':'local imports excluded from repository enumeration and both exports, not deleted','passed':True})
        checks.append({'name':'standalone package contains complete license and both languages','passed':True})
        d['entrypoints'][0]['cwd']='../../'
        (root/'projects'/'test-fixture'/'PROJECT.json').write_text(json.dumps(d),encoding='utf-8')
        run('reject command escaping project','tools/validate_repository.py',expected=1)
    print(json.dumps({'passed':True,'checks':checks,
      'scope':'Isolated functional check of packaging tools, not scientific project validation.'},indent=2))

if __name__=='__main__':main()
