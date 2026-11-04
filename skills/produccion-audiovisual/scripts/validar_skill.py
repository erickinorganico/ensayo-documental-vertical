"""Validate skill structure, links/scenarios and expected installed files; no render/model calls."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata

LINK = re.compile(r'\[[^\]]*\]\((<[^>]+>|[^)\s]+)\)')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def files(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in root.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and '.before-update-' not in p.name}

def slug(text):
    text = unicodedata.normalize('NFC', text.strip().lower())
    return re.sub(r'[^\w\- ]', '', text).replace(' ', '-')

def check_link(md, href, root, errors):
    href = href.strip('<>')
    if href.startswith(('https://', 'http://', 'mailto:')):
        return
    if re.match(r'^[A-Za-z]:[\\/]|^file:|^/', href):
        errors.append(f'{md.relative_to(root)}: absolute local link {href}')
        return
    target, _, anchor = href.partition('#')
    path = (md.parent / target).resolve() if target else md
    if not path.exists():
        errors.append(f'{md.relative_to(root)}: missing link {href}')
    elif anchor and path.suffix == '.md':
        headings = re.findall(r'^#{1,6}\s+(.*?)\s*#*\s*$', path.read_text(encoding='utf-8-sig'), re.M)
        if slug(anchor) not in {slug(h) for h in headings}:
            errors.append(f'{md.relative_to(root)}: missing anchor {href}')

def validate(root, expected=None):
    root = root.resolve()
    errors = []
    skill = root / 'SKILL.md'
    if not skill.is_file():
        return {'root': str(root), 'errors': ['Missing SKILL.md'], 'ok': False}
    text = skill.read_text(encoding='utf-8-sig')
    fm = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.S)
    if not fm:
        errors.append('Missing frontmatter')
    else:
        name = re.search(r'^name:\s*(.+)$', fm[1], re.M)
        desc = re.search(r'^description:\s*(.+)$', fm[1], re.M)
        if not name or not desc:
            errors.append('Missing name/description')
        elif name[1].strip() != root.name:
            errors.append('Skill name must match directory')
        if desc and len(desc[1]) > 1024:
            errors.append('Description exceeds 1024 characters')
    docs = [skill] + sorted((root / 'references').glob('*.md'))
    links = 0
    for md in docs:
        for href in LINK.findall(md.read_text(encoding='utf-8-sig')):
            links += 1
            check_link(md, href, root, errors)
    scenarios = []
    ep = root / 'evals/evals.json'
    if ep.exists():
        scenarios = json.loads(ep.read_text(encoding='utf-8-sig')).get('evals', [])
        ids = set()
        for e in scenarios:
            for key in ('id', 'prompt', 'expected_output', 'expectations', 'must_not', 'reglas'):
                if not e.get(key): errors.append(f'Eval {e.get("id")}: missing {key}')
            if e.get('id') in ids: errors.append('Duplicate eval id')
            ids.add(e.get('id'))
            for rule in e.get('reglas', []):
                check_link(root / 'SKILL.md', rule, root, errors)
    actual = files(root)
    missing, different = [], []
    if expected:
        source = files(expected.resolve())
        missing = sorted(set(source) - set(actual))
        different = sorted(k for k in source.keys() & actual.keys() if source[k] != actual[k])
        if missing or different: errors.append('Installed files differ from expected source')
    return {'root': str(root), 'ok': not errors, 'errors': errors, 'markdown_files': len(docs),
            'links_checked': links, 'scenario_definitions': len(scenarios), 'files': actual,
            'missing': missing, 'different': different}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root', type=Path)
    ap.add_argument('--comparar', type=Path)
    ap.add_argument('--json', type=Path)
    args = ap.parse_args()
    report = validate(args.root, args.comparar)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'files'}, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
