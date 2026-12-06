#!/usr/bin/env python3
"""Build/check the Mew-Design Studio Context Map and generated agent files
(ontology/graph.json, llms.txt, llms-full.txt, and README.md skills index).
No model calls; no design approval or UI compliance is inferred.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glossary

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'ontology/catalog.json'
SCHEMA = ROOT / 'ontology/schema/catalog.schema.json'
GRAPH = ROOT / 'ontology/graph.json'
LLMS_TXT = ROOT / 'llms.txt'
LLMS_FULL_TXT = ROOT / 'llms-full.txt'
README = ROOT / 'README.md'
TRACKS = ('web', 'figma', 'demo', 'documentation')
README_START = '<!-- BEGIN:ONTOLOGY_SKILLS -->'
README_END = '<!-- END:ONTOLOGY_SKILLS -->'

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def extract_frontmatter_description(text):
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    if not m:
        return ''
    body = m.group(1)
    dm = re.search(r'^description:\s*(.+)$', body, re.M)
    if not dm:
        return ''
    val = dm.group(1).strip()
    if val in ('>', '|', '>-', '|-'):
        lines = []
        after = body[dm.end():].splitlines()
        for line in after:
            if not line.strip():
                continue
            if line.startswith('  ') or line.startswith('\t'):
                lines.append(line.strip())
            else:
                break
        val = ' '.join(lines)
    return val.strip('"').strip("'").strip()

def validate_catalog_schema(catalog):
    schema = json.loads(SCHEMA.read_text())
    req = set(schema['required'])
    assert req.issubset(catalog.keys()), f'Catalog missing required keys: {req - set(catalog.keys())}'
    allowed = set(schema['properties'].keys())
    assert set(catalog.keys()).issubset(allowed), f'Catalog has unexpected keys: {set(catalog.keys()) - allowed}'
    assert catalog['version'] == 2, 'Catalog version must be 2'
    valid_tracks = set(TRACKS)
    for d in catalog['documents']:
        assert set(d.keys()) == {'id', 'path', 'tracks', 'authority', 'enforcement'}, f"Invalid document entry: {d.get('id')}"
        assert set(d['tracks']).issubset(valid_tracks) and d['tracks'], f"Invalid tracks on {d['id']}"
    for r in catalog['roles']:
        assert set(r.keys()) == {'id', 'path', 'tracks', 'permission'}, f"Invalid role entry: {r.get('id')}"
        assert r['permission'] in ('read_only', 'write_scoped'), f"Invalid permission on {r['id']}"
        assert set(r['tracks']).issubset(valid_tracks) and r['tracks'], f"Invalid tracks on {r['id']}"
    for w in catalog['workflows']:
        assert set(w.keys()) == {'id', 'path', 'tracks'}, f"Invalid workflow entry: {w.get('id')}"
        assert set(w['tracks']).issubset(valid_tracks) and w['tracks'], f"Invalid tracks on {w['id']}"
    assert set(catalog['skill_tiers'].keys()) == {'always_on', 'context_triggered', 'user_invoked'}, 'Invalid skill_tiers keys'

def build():
    catalog = json.loads(CATALOG.read_text())
    validate_catalog_schema(catalog)
    nodes, edges = [], []
    def add(id, kind, **kw):
        nodes.append(dict(id=id, type=kind, **kw))
    for track in TRACKS:
        add('track:'+track, 'Track')
    for doc in catalog['documents']:
        path = doc['path']
        text = (ROOT/path).read_text()
        add(doc['id'], 'RuleDocument', **{k:v for k,v in doc.items() if k!='id'}, sha256=digest(text))
        for track in doc['tracks']:
            edges.append([doc['id'], 'applies_to', 'track:'+track])
        # Keep full source sections, including qualifiers and nested bullets.
        # Sections are retrieval units, not executable predicates.
        headings = list(re.finditer(r'^#{1,6} .+$', text, re.M))
        for index, match in enumerate(headings):
            end = headings[index+1].start() if index+1<len(headings) else len(text)
            id = doc['id']+':section:'+str(index+1)
            add(id, 'RuleSection', title=match.group().lstrip('# '), text=text[match.start():end].strip(),
                source=path, line=text[:match.start()].count('\n')+1, status='recorded',
                enforcement=doc['enforcement'])
            edges.append([id,'part_of',doc['id']])

    tier_by_skill = {}
    for tier, names in catalog.get('skill_tiers', {}).items():
        for name in names:
            tier_by_skill[name] = tier
    roles_by_id = {r['id']: r for r in catalog.get('roles', [])}
    workflows_by_id = {w['id']: w for w in catalog.get('workflows', [])}

    for folder, kind in [('skills','Skill'),('roles','Role'),('workflows','Workflow')]:
        paths = sorted((ROOT/'.agents'/folder).glob('*/SKILL.md' if folder=='skills' else '*.md'))
        for path in paths:
            name = path.parent.name if kind=='Skill' else path.stem
            nid = kind.lower()+':'+name
            text = path.read_text()
            extra = {}
            if kind == 'Skill':
                extra['tier'] = tier_by_skill.get(name, 'unclassified')
                desc = extract_frontmatter_description(text)
                if desc:
                    extra['description'] = desc
            elif kind == 'Role' and nid in roles_by_id:
                extra['tracks'] = roles_by_id[nid]['tracks']
                extra['permission'] = roles_by_id[nid]['permission']
                for track in extra['tracks']:
                    edges.append([nid, 'applies_to', 'track:'+track])
            elif kind == 'Workflow' and nid in workflows_by_id:
                extra['tracks'] = workflows_by_id[nid]['tracks']
                for track in extra['tracks']:
                    edges.append([nid, 'applies_to', 'track:'+track])
            add(nid, kind, path=str(path.relative_to(ROOT)), sha256=digest(text), **extra)

    known = {n['id']:n for n in nodes}
    # Only explicit backticked names become mentions, never inferred permissions.
    for node in list(nodes):
        if node['type'] not in ('RuleDocument','Role','Workflow'):
            continue
        for name in set(re.findall(r'`([a-z][a-z0-9_-]+)`', (ROOT/node['path']).read_text())):
            for prefix in ('skill:','role:','workflow:','policy:'):
                target=prefix+name
                if target in known and target!=node['id']:
                    edges.append([node['id'],'mentions',target])
    glossary.extend_graph(ROOT, nodes, edges)
    return {
        'schema_version': 2,
        'default_ui_skills': catalog['default_ui_skills'],
        'skill_tiers': catalog.get('skill_tiers', {}),
        'nodes': nodes,
        'edges': sorted(edges),
    }

def render_llms_txt(graph):
    nodes = {n['id']: n for n in graph['nodes']}
    rules = [n for n in graph['nodes'] if n['type'] == 'RuleDocument']
    roles = [n for n in graph['nodes'] if n['type'] == 'Role']
    workflows = [n for n in graph['nodes'] if n['type'] == 'Workflow']
    tiers = graph['skill_tiers']
    total_skills = sum(len(v) for v in tiers.values())
    lines = [
        '# Mew-Design Studio',
        '',
        '> Generated from `ontology/catalog.json` by `python3 tools/ontology.py build`. Do not edit by hand.',
        '',
        f'Studio operating system with {len(rules)} core rules, {len(roles)} roles, {len(workflows)} workflows, and {total_skills} skills across 4 tracks (`web`, `figma`, `demo`, `documentation`).',
        '',
        '## Entry Points',
        '- `AGENTS.md` / `.agents/AGENTS.md` — task routing and mandatory ontology query protocol',
        '- `ontology/catalog.json` — single source of truth (validated by `ontology/schema/catalog.schema.json`)',
        '- `ontology/graph.json` — generated Studio Context Map',
        '- `python3 tools/ontology.py query --track <track> [--subject <term>]` — retrieve context map for a task',
        '',
        '## Core Rules',
    ]
    for r in rules:
        lines.append(f"- `{r['id']}` ({r['path']}): tracks={', '.join(r['tracks'])}")
    lines += ['', '## Roles']
    for r in roles:
        lines.append(f"- `{r['id']}` ({r['path']}): permission={r['permission']}, tracks={', '.join(r['tracks'])}")
    lines += ['', '## Workflows']
    for w in workflows:
        lines.append(f"- `{w['id']}` ({w['path']}): tracks={', '.join(w['tracks'])}")
    lines += ['', f'## Skills ({total_skills})']
    for tier, label in [
        ('always_on', 'Always-On Default (every UI task)'),
        ('context_triggered', 'Context-Triggered'),
        ('user_invoked', 'User-Invoked Only'),
    ]:
        names = tiers[tier]
        lines.append(f"- **{label} ({len(names)}):** {', '.join(f'`{s}`' for s in names)}")
    lines += ['', '## Glossary', '- `GLOSSARY.md` — generated Vietnamese studio vocabulary', '- `ontology/glossary.json` — term IDs, aliases, definitions and explicit graph references']
    return '\n'.join(lines) + '\n'

def render_llms_full_txt(graph):
    nodes = {n['id']: n for n in graph['nodes']}
    lines = [render_llms_txt(graph).rstrip(), '', '## Skill Details']
    for tier, label in [
        ('always_on', 'Always-On Default'),
        ('context_triggered', 'Context-Triggered'),
        ('user_invoked', 'User-Invoked Only'),
    ]:
        lines += ['', f'### {label}']
        for name in graph['skill_tiers'][tier]:
            node = nodes['skill:' + name]
            desc = node.get('description', 'See SKILL.md')
            lines.append(f"- `{name}` (`{node['path']}`): {desc}")
    return '\n'.join(lines) + '\n'

def render_readme_skills_block(graph):
    nodes = {n['id']: n for n in graph['nodes']}
    tiers = graph['skill_tiers']
    total = sum(len(v) for v in tiers.values())
    def short_desc(name):
        desc = nodes['skill:' + name].get('description', '')
        if len(desc) > 180:
            desc = desc[:177].rstrip() + '…'
        return desc
    lines = [
        README_START,
        f'## 🧰 4. Phân tầng Kích hoạt {total} Core Skills',
        '',
        '*(Khối này được sinh tự động từ `ontology/catalog.json` qua `python3 tools/ontology.py build` — không sửa tay.)*',
        '',
        f'### Lớp 1: Mặc định luôn bật cho mọi UI (Always-On — {len(tiers["always_on"])} skills)',
        '*(Áp dụng tự động qua rule `ui-craft-standards.md`, tự mở sub-doc khi cần chi tiết)*',
    ]
    for s in tiers['always_on']:
        lines.append(f"- [`{s}`]({nodes['skill:'+s]['path']}): {short_desc(s)}")
    lines += [
        '',
        'Đọc cả 9 file `SKILL.md` trước tác vụ UI; các tài liệu chuyên sâu chỉ nạp khi cần. Áp dụng theo nền tảng và phạm vi role; đánh dấu không áp dụng khi cần.',
        '',
        f'### Lớp 2: Tự động gọi theo ngữ cảnh công việc (Context-Triggered — {len(tiers["context_triggered"])} skills)',
    ]
    for s in tiers['context_triggered']:
        lines.append(f"- [`{s}`]({nodes['skill:'+s]['path']}): {short_desc(s)}")
    lines += [
        '',
        f'### Lớp 3: Chỉ chạy khi người dùng gọi đích danh (User-Invoked QA/Review/Explore — {len(tiers["user_invoked"])} skills)',
    ]
    for s in tiers['user_invoked']:
        lines.append(f"- [`{s}`]({nodes['skill:'+s]['path']}): {short_desc(s)}")
    lines.append(README_END)
    return '\n'.join(lines)

def sync_readme(readme_text, graph):
    block = render_readme_skills_block(graph)
    pattern = re.compile(re.escape(README_START) + r'.*?' + re.escape(README_END), re.S)
    assert pattern.search(readme_text), f'README.md missing {README_START} / {README_END} markers'
    return pattern.sub(lambda _: block, readme_text, count=1)

def validate(graph):
    ids=[n['id'] for n in graph['nodes']]
    assert len(ids)==len(set(ids)), 'Duplicate node ID'
    known=set(ids)
    defaults=graph['default_ui_skills']
    assert len(defaults)==9 and len(set(defaults))==9, 'Expected nine default UI skills'
    assert all('skill:'+s in known for s in defaults), 'Missing default skill'

    tiers = graph.get('skill_tiers', {})
    assert set(tiers.get('always_on', [])) == set(defaults), 'skill_tiers.always_on must match default_ui_skills'
    all_tiered = [s for names in tiers.values() for s in names]
    assert len(all_tiered) == len(set(all_tiered)), 'Duplicate skill across tiers'
    actual_skills = {n['id'].split(':', 1)[1] for n in graph['nodes'] if n['type'] == 'Skill'}
    assert set(all_tiered) == actual_skills, 'Skill tier coverage differs from skills directory'

    for n in graph['nodes']:
        if n['type'] == 'Role':
            assert 'tracks' in n and 'permission' in n, 'Role missing tracks/permission in catalog: '+n['id']
        if n['type'] == 'Workflow':
            assert 'tracks' in n, 'Workflow missing tracks in catalog: '+n['id']

    for a,rel,b in graph['edges']:
        assert a in known and b in known, 'Dangling edge: '+str((a,rel,b))
        assert rel in ('applies_to','part_of','mentions','defines','related_to'), 'Unknown relation'
    docs=[n for n in graph['nodes'] if n['type']=='RuleDocument']
    actual={str(p.relative_to(ROOT)) for p in (ROOT/'.agents/rules').glob('*.md')}
    assert {n['path'] for n in docs}==actual, 'Rule catalog coverage differs from rules directory'
    for n in graph['nodes']:
        if 'path' in n:
            assert digest((ROOT/n['path']).read_text())==n['sha256'], 'Stale source: '+n['path']
    for term in graph['nodes']:
        if term['type']=='Term':
            for path, sha in term['source_hashes'].items():
                assert digest((ROOT/path).read_text())==sha, 'Stale glossary source: '+path
    return len(docs)

def query(graph, track, subject):
    applies = {a for a,r,b in graph['edges'] if r=='applies_to' and b=='track:'+track}
    docids = {n['id'] for n in graph['nodes'] if n['type']=='RuleDocument' and n['id'] in applies}
    sections = {a for a,r,b in graph['edges'] if r=='part_of' and b in docids}
    selected = [n for n in graph['nodes'] if n['id'] in sections]
    # A subject narrows discovery only. Always return mandatory document paths.
    terms = glossary.find_terms(graph, subject)
    search_terms = [subject] + [s for t in terms for s in [t['label'], *t['aliases']]]
    matches = [n for n in selected if not subject or any(s.casefold() in n['text'].casefold() for s in search_terms)]
    related = {b for a,r,b in graph['edges'] if r=='mentions' and a in applies}
    workflows = [
        {'id': n['id'], 'path': n['path']}
        for n in graph['nodes'] if n['type']=='Workflow' and n['id'] in applies
    ]
    roles = [
        {'id': n['id'], 'path': n['path'], 'permission': n['permission']}
        for n in graph['nodes'] if n['type']=='Role' and n['id'] in applies
    ]
    term_related={id for t in terms for id in t['related_nodes']}
    return {
        'glossary_terms': terms,
        'glossary_resources': [n for n in graph['nodes'] if n['id'] in term_related],
        'track': track,
        'subject': subject,
        'default_ui_skills': graph['default_ui_skills'] if track!='documentation' else [],
        'mandatory_sources': sorted(n['path'] for n in graph['nodes'] if n['id'] in docids),
        'workflows': workflows,
        'roles': roles,
        'skill_tiers': graph.get('skill_tiers', {}),
        'matches': matches,
        'related_resources': [n for n in graph['nodes'] if n['id'] in related],
        'limits': 'Read complete mandatory sources. No match means missing context, not permission. No UI gate has run. Resolve fidelity and conflicts with the designer; do not infer approval.'
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['build','check','query'])
    p.add_argument('--track',choices=TRACKS)
    p.add_argument('--subject',default='')
    args=p.parse_args()
    if args.command=='build':
        graph=build();validate(graph)
        (ROOT/'GLOSSARY.md').write_text(glossary.render(graph))
        GRAPH.write_text(json.dumps(graph,ensure_ascii=False,indent=2)+'\n')
        LLMS_TXT.write_text(render_llms_txt(graph))
        LLMS_FULL_TXT.write_text(render_llms_full_txt(graph))
        README.write_text(sync_readme(README.read_text(), graph))
        print(f"Built {len(graph['nodes'])} nodes, {len(graph['edges'])} edges; updated graph.json, llms.txt, llms-full.txt, README.md")
    else:
        graph=json.loads(GRAPH.read_text());validate(graph)
        built=build()
        assert (ROOT/'GLOSSARY.md').read_text()==glossary.render(built), 'GLOSSARY.md is stale; run build'
        assert graph==built, 'ontology/graph.json is stale; run build'
        assert LLMS_TXT.exists() and LLMS_TXT.read_text()==render_llms_txt(built), 'llms.txt is stale; run build'
        assert LLMS_FULL_TXT.exists() and LLMS_FULL_TXT.read_text()==render_llms_full_txt(built), 'llms-full.txt is stale; run build'
        assert sync_readme(README.read_text(), built)==README.read_text(), 'README.md skills section is stale; run build'
        if args.command=='check':
            print('OK: catalog schema, 6 rules, all skills/roles/workflows, graph.json, llms.txt, llms-full.txt and README.md are current')
        else:
            p.error('--track is required') if not args.track else None
            print(json.dumps(query(graph,args.track,args.subject),ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
