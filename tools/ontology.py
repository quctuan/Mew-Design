#!/usr/bin/env python3
"""Build/check a source-linked Studio Context Map; retrieve by explicit task scope.
No model calls; no design approval or UI compliance is inferred.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / 'ontology/graph.json'
TRACKS = ('web', 'figma', 'demo', 'documentation')

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def build():
    catalog = json.loads((ROOT / 'ontology/catalog.json').read_text())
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
            extra = {}
            if kind == 'Skill':
                extra['tier'] = tier_by_skill.get(name, 'unclassified')
            elif kind == 'Role' and nid in roles_by_id:
                extra['tracks'] = roles_by_id[nid]['tracks']
                extra['permission'] = roles_by_id[nid]['permission']
                for track in extra['tracks']:
                    edges.append([nid, 'applies_to', 'track:'+track])
            elif kind == 'Workflow' and nid in workflows_by_id:
                extra['tracks'] = workflows_by_id[nid]['tracks']
                for track in extra['tracks']:
                    edges.append([nid, 'applies_to', 'track:'+track])
            add(nid, kind, path=str(path.relative_to(ROOT)), sha256=digest(path.read_text()), **extra)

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
    return {
        'schema_version': 2,
        'default_ui_skills': catalog['default_ui_skills'],
        'skill_tiers': catalog.get('skill_tiers', {}),
        'nodes': nodes,
        'edges': sorted(edges),
    }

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
        assert rel in ('applies_to','part_of','mentions'), 'Unknown relation'
    docs=[n for n in graph['nodes'] if n['type']=='RuleDocument']
    actual={str(p.relative_to(ROOT)) for p in (ROOT/'.agents/rules').glob('*.md')}
    assert {n['path'] for n in docs}==actual, 'Rule catalog coverage differs from rules directory'
    for n in graph['nodes']:
        if 'path' in n:
            assert digest((ROOT/n['path']).read_text())==n['sha256'], 'Stale source: '+n['path']
    return len(docs)

def query(graph, track, subject):
    applies = {a for a,r,b in graph['edges'] if r=='applies_to' and b=='track:'+track}
    docids = {n['id'] for n in graph['nodes'] if n['type']=='RuleDocument' and n['id'] in applies}
    sections = {a for a,r,b in graph['edges'] if r=='part_of' and b in docids}
    selected = [n for n in graph['nodes'] if n['id'] in sections]
    # A subject narrows discovery only. Always return mandatory document paths.
    matches = [n for n in selected if not subject or subject.casefold() in n['text'].casefold()]
    related = {b for a,r,b in graph['edges'] if r=='mentions' and a in applies}
    workflows = [
        {'id': n['id'], 'path': n['path']}
        for n in graph['nodes'] if n['type']=='Workflow' and n['id'] in applies
    ]
    roles = [
        {'id': n['id'], 'path': n['path'], 'permission': n['permission']}
        for n in graph['nodes'] if n['type']=='Role' and n['id'] in applies
    ]
    return {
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
        GRAPH.write_text(json.dumps(graph,ensure_ascii=False,indent=2)+'\n')
        print(f"Built {len(graph['nodes'])} nodes and {len(graph['edges'])} edges")
    else:
        graph=json.loads(GRAPH.read_text());validate(graph)
        assert graph==build(), 'Graph is stale; run build'
        if args.command=='check':
            print('OK: all six rule documents, skills, roles and workflows covered; sources, IDs and edges valid; graph current')
        else:
            p.error('--track is required') if not args.track else None
            print(json.dumps(query(graph,args.track,args.subject),ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
