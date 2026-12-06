#!/usr/bin/env python3
"""Build/check a source-linked policy graph; retrieve by explicit task scope.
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
    for folder, kind in [('skills','Skill'),('roles','Role'),('workflows','Workflow')]:
        paths = sorted((ROOT/'.agents'/folder).glob('*/SKILL.md' if folder=='skills' else '*.md'))
        for path in paths:
            name = path.parent.name if kind=='Skill' else path.stem
            add(kind.lower()+':'+name, kind, path=str(path.relative_to(ROOT)), sha256=digest(path.read_text()))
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
    return {'schema_version':1,'default_ui_skills':catalog['default_ui_skills'],'nodes':nodes,'edges':sorted(edges)}

def validate(graph):
    ids=[n['id'] for n in graph['nodes']]
    assert len(ids)==len(set(ids)), 'Duplicate node ID'
    known=set(ids)
    defaults=graph['default_ui_skills']
    assert len(defaults)==9 and len(set(defaults))==9, 'Expected nine default UI skills'
    assert all('skill:'+s in known for s in defaults), 'Missing default skill'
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
    docids={a for a,r,b in graph['edges'] if r=='applies_to' and b=='track:'+track}
    sections={a for a,r,b in graph['edges'] if r=='part_of' and b in docids}
    selected=[n for n in graph['nodes'] if n['id'] in sections]
    # A subject narrows discovery only. Always return mandatory document paths.
    matches=[n for n in selected if not subject or subject.casefold() in n['text'].casefold()]
    related={b for a,r,b in graph['edges'] if r=='mentions' and a in docids}
    return {'track':track,'subject':subject,'default_ui_skills':graph['default_ui_skills'] if track!='documentation' else [],'mandatory_sources':sorted(n['path'] for n in graph['nodes'] if n['id'] in docids),
            'matches':matches,'related_resources':[n for n in graph['nodes'] if n['id'] in related],
            'limits':'Read complete mandatory sources. No match means missing context, not permission. No UI gate has run. Resolve fidelity and conflicts with the designer; do not infer approval.'}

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
            print('OK: all six rule documents covered; sources, IDs and edges valid; graph current')
        else:
            p.error('--track is required') if not args.track else None
            print(json.dumps(query(graph,args.track,args.subject),ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
