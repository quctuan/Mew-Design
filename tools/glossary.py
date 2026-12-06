"""Explicit studio vocabulary; definitions never grant execution permission."""
import hashlib
import json
import re
from pathlib import Path

TYPES = {'Track', 'RuleDocument', 'RuleSection', 'Skill', 'Role', 'Workflow'}

def normalize(value):
    return ' '.join(value.casefold().split())

def validate_terms(data, root):
    assert set(data)=={'version','terms'} and data['version']==1, 'Invalid glossary version/keys'
    assert isinstance(data['terms'],list) and data['terms'], 'Empty glossary'
    ids, names = set(), {}
    for t in data['terms']:
        assert set(t)=={'id','label','aliases','definition','distinction','sources','related_nodes','defines_type'}, 'Invalid term fields'
        assert re.fullmatch(r'term:[a-z][a-z0-9-]*',t['id']), 'Invalid term ID'
        assert t['id'] not in ids, 'Duplicate term ID'
        ids.add(t['id'])
        for key in ('label','definition','distinction'):
            assert isinstance(t[key],str) and t[key].strip(), 'Missing '+key
        for key in ('aliases','sources','related_nodes'):
            assert isinstance(t[key],list) and all(isinstance(s,str) and s.strip() for s in t[key]), 'Invalid '+key
        assert t['sources'], 'Missing term source'
        for name in [t['id'].split(':',1)[1],t['label'],*t['aliases']]:
            key=normalize(name)
            assert key not in names or names[key]==t['id'], 'Ambiguous glossary name: '+name
            names[key]=t['id']
        assert t['defines_type'] is None or t['defines_type'] in TYPES, 'Unknown entity type'
        for source in t['sources']:
            path=root/source
            assert not Path(source).is_absolute() and '..' not in Path(source).parts, 'Invalid source path'
            assert root.resolve() in path.resolve().parents, 'Source escapes repository'
            assert path.is_file(), 'Missing glossary source: '+source
    return data['terms']

def extend_graph(root, nodes, edges):
    path=root/'ontology/glossary.json'
    terms=validate_terms(json.loads(path.read_text()),root)
    known={n['id'] for n in nodes}
    nodes.append({'id':'glossary:studio','type':'GlossaryDocument','path':'ontology/glossary.json','sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    for kind in sorted(TYPES):
        nodes.append({'id':'type:'+kind,'type':'EntityType','label':kind})
    for t in terms:
        for target in t['related_nodes']:
            assert target in known, 'Unknown glossary reference: '+target
        nodes.append(dict(t,type='Term',status='recorded',source_hashes={s:hashlib.sha256((root/s).read_bytes()).hexdigest() for s in t['sources']}))
        edges.append([t['id'],'part_of','glossary:studio'])
        for target in t['related_nodes']:
            edges.append([t['id'],'related_to',target])
        if t['defines_type']:
            edges.append([t['id'],'defines','type:'+t['defines_type']])

def find_terms(graph, subject):
    terms=[n for n in graph['nodes'] if n['type']=='Term']
    if not subject.strip():return terms
    key=normalize(subject)
    return [t for t in terms if key in {normalize(s) for s in [t['id'],t['id'].split(':',1)[1],t['label'],*t['aliases']]}]

def render(graph):
    nodes={n['id']:n for n in graph['nodes']}
    lines=['# Glossary — Thuật ngữ Mew-Design','',
           '> Sinh từ `ontology/glossary.json` bằng `python3 tools/ontology.py build`. Sửa nguồn JSON, không sửa bảng này bằng tay.','',
           'Glossary thống nhất cách hiểu; Ontology nối thuật ngữ với loại đối tượng và tài nguyên thật. Định nghĩa không tự tạo policy mới hoặc quyền thực thi.','',
           '| Thuật ngữ / cách gọi khác | Định nghĩa | Phân biệt | Nguồn và liên kết Ontology |',
           '| --- | --- | --- | --- |']
    def cell(s):return s.replace('|','\\|').replace('\n',' ')
    for t in graph['nodes']:
        if t['type']!='Term':continue
        refs=[f'[{s}]({s})' for s in t['sources']]
        refs += [f'[{id}]({nodes[id]["path"]})' for id in t['related_nodes']]
        if t['defines_type']:refs.append('defines: `'+t['defines_type']+'`')
        lines.append('| '+' | '.join(map(cell,[t['label']+' ('+', '.join(t['aliases'])+')',t['definition'],t['distinction'],'; '.join(refs)]))+' |')
    lines += ['', '## Ví dụ tra cứu bằng tiếng Việt','', '```sh',
              'python3 tools/ontology.py query --track figma --subject "nút bấm"',
              'python3 tools/ontology.py query --track figma --subject "chỉ đọc"','```','',
              'Query giải nghĩa alias, tìm các đoạn theo nhãn/cách gọi của thuật ngữ và trả related_nodes hiện có. Nguồn bắt buộc, track và quyền của role vẫn giữ nguyên. Không tìm thấy thuật ngữ không có nghĩa được phép đoán.','']
    return '\n'.join(lines)
