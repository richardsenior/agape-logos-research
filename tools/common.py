"""Small standard-library helpers for the research collection."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {'ZNANE', 'DEFINICJA', 'WYNIK_NUMERYCZNY', 'HIPOTEZA',
            'OBOWIĄZEK_DOWODOWY', 'OBRAZ', 'TRANSFER'}
CATEGORIES = {'method', 'research_prototype', 'benchmark', 'hypothesis_lab'}
IGNORE_DIRS = {'.git', '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache',
               '.venv', 'venv', 'node_modules', 'dist', '.DS_Store'}

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def valid_slug(slug):
    return isinstance(slug, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) is not None

def within(base, relative, must_exist=True):
    base = Path(base).resolve()
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError(f'Expected a relative path: {relative!r}')
    target = (base / relative).resolve()
    if target != base and base not in target.parents:
        raise ValueError(f'Path leaves project: {relative!r}')
    if must_exist and not target.exists():
        raise ValueError(f'Missing path: {relative}')
    return target

def project_paths(root=ROOT):
    return sorted(p for p in (Path(root) / 'projects').glob('*') if p.is_dir())

def publication_exclusions(root):
    """Resolve project-local publication exclusions without deleting local data.

    PUBLICATION_EXCLUDES.json supports exact relative ``excluded_paths`` and
    recursive directory ``excluded_prefixes``. An ``entries`` list may also
    document individual paths as strings or objects containing ``path``.
    Manifests apply only inside their own project directory. Invalid or escaping
    paths fail closed instead of silently publishing supposedly excluded data.
    """
    root = Path(root).resolve()
    exact, prefixes = set(), set()
    manifests = []
    for candidate in root.rglob('PUBLICATION_EXCLUDES.json'):
        if any(part in IGNORE_DIRS for part in candidate.relative_to(root).parts):
            continue
        if (candidate.parent / 'PROJECT.json').is_file():
            manifests.append(candidate)
    # Also honour a project manifest when an individual subtree is enumerated.
    for parent in (root, *root.parents):
        manifest = parent / 'PUBLICATION_EXCLUDES.json'
        if (parent / 'PROJECT.json').is_file() and manifest.is_file():
            if manifest not in manifests:
                manifests.append(manifest)
            break
    for manifest in manifests:
        data = read_json(manifest)
        if not isinstance(data, dict):
            raise ValueError(f'{manifest}: expected an object')
        paths = data.get('excluded_paths', [])
        directories = data.get('excluded_prefixes', [])
        entries = data.get('entries', [])
        if not all(isinstance(items, list) for items in (paths, directories, entries)):
            raise ValueError(f'{manifest}: exclusion fields must be lists')
        paths = list(paths)
        for entry in entries:
            if isinstance(entry, str):
                paths.append(entry)
            elif isinstance(entry, dict) and isinstance(entry.get('path'), str):
                paths.append(entry['path'])
            else:
                raise ValueError(f'{manifest}: each entry needs a relative path')
        for items, target_set in ((paths, exact), (directories, prefixes)):
            for relative in items:
                if (not isinstance(relative, str) or not relative.strip()
                        or '\\' in relative or ':' in relative
                        or any(part in {'.', '..'} for part in relative.split('/'))
                        or any(char in relative for char in '*?[]')):
                    raise ValueError(f'{manifest}: unsafe exclusion path {relative!r}')
                target = within(manifest.parent, relative, must_exist=False)
                if target == manifest.parent.resolve():
                    raise ValueError(f'{manifest}: cannot exclude the project root')
                target_set.add(target)
    return exact, prefixes

def files_under(root):
    root = Path(root)
    exact, prefixes = publication_exclusions(root)
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root)
        if any(part in IGNORE_DIRS for part in rel.parts):
            continue
        resolved = p.resolve()
        if resolved in exact or any(prefix == resolved or prefix in resolved.parents for prefix in prefixes):
            continue
        if p.is_file() and p.suffix not in {'.pyc', '.pyo'}:
            yield p

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()

def project_errors(directory, allow_draft=False):
    directory = Path(directory)
    errors = []
    for name in ('README.md', 'PROJECT.json', 'PROVENANCE.json'):
        if not (directory / name).is_file():
            errors.append(f'missing {name}')
    if not (directory / 'PROJECT.json').exists():
        return errors
    try:
        data = read_json(directory / 'PROJECT.json')
    except (ValueError, OSError) as exc:
        return errors + [f'invalid PROJECT.json: {exc}']
    required = ('id', 'title', 'summary', 'category', 'versions', 'strengths',
                'limitations', 'next_step', 'requirements', 'entrypoints',
                'verification', 'license', 'sources', 'claims')
    errors.extend(f'missing field {key}' for key in required if key not in data)
    if not valid_slug(data.get('id')) or data.get('id') != directory.name:
        errors.append('id must be a safe slug matching the folder name')
    if data.get('category') not in CATEGORIES:
        errors.append('unknown category')
    for key in ('title', 'summary', 'next_step', 'license'):
        if not isinstance(data.get(key), str) or not data.get(key, '').strip():
            errors.append(f'{key} must be a nonempty string')
    for key in ('versions', 'strengths', 'limitations', 'sources', 'claims', 'entrypoints'):
        if not isinstance(data.get(key), list):
            errors.append(f'{key} must be a list')
        elif not data[key] and not allow_draft:
            errors.append(f'{key} must not be empty for an included project')
    try:
        if 'requirements' in data:
            within(directory, data['requirements'])
    except ValueError as exc:
        errors.append(str(exc))
    for index, entry in enumerate(data.get('entrypoints', [])):
        if not isinstance(entry, dict):
            errors.append(f'entrypoint {index} must be an object'); continue
        cmd = entry.get('command')
        if not isinstance(cmd, list) or not cmd or any(not isinstance(x, str) for x in cmd):
            errors.append(f'entrypoint {index}: command must be a nonempty argv list')
        if entry.get('kind') not in {'smoke', 'reproduce', 'audit', 'demo'}:
            errors.append(f'entrypoint {index}: unknown kind')
        try:
            working = within(directory, entry.get('cwd', '.'))
            if isinstance(cmd, list) and len(cmd) > 1 and cmd[0] in {'python', 'python3'} and not cmd[1].startswith('-'):
                within(working, cmd[1])
        except ValueError as exc:
            errors.append(f'entrypoint {index}: {exc}')
    for index, claim in enumerate(data.get('claims', [])):
        if not isinstance(claim, dict):
            errors.append(f'claim {index} must be an object'); continue
        if not claim.get('statement') or claim.get('status') not in STATUSES:
            errors.append(f'claim {index}: statement/status missing or invalid')
        if not claim.get('limits'):
            errors.append(f'claim {index}: missing limits')
        try:
            within(directory, claim.get('evidence', ''))
        except ValueError as exc:
            errors.append(f'claim {index}: {exc}')
    verify = data.get('verification', {})
    if not isinstance(verify, dict):
        errors.append('verification must be an object')
    else:
        if verify.get('status') not in {'passed', 'partial', 'not_run', 'source_review', 'blocked_external_data'}:
            errors.append('invalid verification status')
        if not verify.get('date') or not verify.get('details'):
            errors.append('verification date/details missing')
        try:
            within(directory, verify.get('report', ''))
        except ValueError as exc:
            errors.append(f'verification: {exc}')
    for source in data.get('sources', []):
        if not isinstance(source, dict):
            errors.append('source must be an object'); continue
        if str(source.get('url', '')).startswith(('https://', 'http://')):
            continue
        if source.get('kind') == 'original' and source.get('path'):
            try:
                within(directory, source['path'])
            except ValueError as exc:
                errors.append(f'original source: {exc}')
        else:
            errors.append('source must have a URL, or kind=original with a local path')
    return errors
