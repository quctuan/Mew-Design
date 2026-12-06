import copy
import importlib.util
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('ontology',Path(__file__).parents[1]/'tools/ontology.py')
o=importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)

class OntologyTests(unittest.TestCase):
    def setUp(self):
        self.graph=o.build()
    def test_scope_routes_figma_not_web(self):
        figma=o.query(self.graph,'figma','Button')
        web=o.query(self.graph,'web','Button')
        path='.agents/rules/figma-workflow.md'
        self.assertIn(path,figma['mandatory_sources'])
        self.assertNotIn(path,web['mandatory_sources'])
        self.assertTrue(figma['matches'])
    def test_no_match_keeps_safety_sources(self):
        result=o.query(self.graph,'figma','nonexistent subject')
        self.assertEqual(result['matches'],[])
        self.assertIn('.agents/rules/designer-in-the-loop.md',result['mandatory_sources'])
    def test_dangling_edge_rejected(self):
        self.graph['edges'].append(['missing','mentions','track:figma'])
        with self.assertRaises(AssertionError):o.validate(self.graph)
    def test_stale_source_rejected(self):
        next(n for n in self.graph['nodes'] if 'sha256' in n)['sha256']='wrong'
        with self.assertRaises(AssertionError):o.validate(self.graph)
    def test_duplicate_id_rejected(self):
        self.graph['nodes'].append(copy.deepcopy(self.graph['nodes'][0]))
        with self.assertRaises(AssertionError):o.validate(self.graph)
    def test_all_sections_preserve_source(self):
        for n in self.graph['nodes']:
            if n['type']=='RuleSection':
                lines=(o.ROOT/n['source']).read_text().splitlines()
                self.assertEqual(lines[n['line']-1],n['text'].splitlines()[0])
                self.assertEqual(n['status'],'recorded')
        self.assertEqual(o.validate(self.graph),6)

    def test_default_skills_follow_track(self):
        expected=set(self.graph['default_ui_skills'])
        self.assertEqual(len(expected),9)
        for track in ('web','figma','demo'):
            self.assertEqual(set(o.query(self.graph,track,'')['default_ui_skills']),expected)
        self.assertEqual(o.query(self.graph,'documentation','')['default_ui_skills'],[])
    def test_missing_default_skill_rejected(self):
        self.graph['default_ui_skills'][0]='nonexistent-skill'
        with self.assertRaises(AssertionError):o.validate(self.graph)
    def test_context_map_routes_workflows_and_roles(self):
        web=o.query(self.graph,'web','')
        figma=o.query(self.graph,'figma','')
        self.assertIn('workflow:web-ui-ship',{w['id'] for w in web['workflows']})
        self.assertIn('workflow:figma-production-ship',{w['id'] for w in figma['workflows']})
        self.assertEqual({r['id'] for r in figma['roles']},{'role:ui-builder','role:figma-auditor','role:design-critic'})
        self.assertEqual({r['id'] for r in web['roles']},{'role:design-critic'})
    def test_all_skills_classified_in_tiers(self):
        skills={n['id'].split(':',1)[1] for n in self.graph['nodes'] if n['type']=='Skill'}
        tiered={s for names in self.graph['skill_tiers'].values() for s in names}
        self.assertEqual(skills,tiered)
        self.assertIn('pick-design-tools',self.graph['skill_tiers']['user_invoked'])
    def test_generated_llms_and_readme_sync(self):
        llms=o.render_llms_txt(self.graph)
        llms_full=o.render_llms_full_txt(self.graph)
        self.assertIn('pick-design-tools',llms)
        self.assertIn('## Skill Details',llms_full)
        synced=o.sync_readme(o.README.read_text(),self.graph)
        self.assertIn(o.README_START,synced)
        self.assertIn('pick-design-tools',synced)
    def test_catalog_schema_rejects_invalid_permission(self):
        import json
        bad=json.loads(o.CATALOG.read_text())
        bad['roles'][0]['permission']='admin'
        with self.assertRaises(AssertionError):o.validate_catalog_schema(bad)

    def test_glossary_alias_expands_button_search(self):
        result=o.query(self.graph,'figma','  NÚT BẤM  ')
        self.assertEqual([t['id'] for t in result['glossary_terms']],['term:button'])
        self.assertTrue(result['matches'])
        self.assertIn('policy:figma-workflow',{n['id'] for n in result['glossary_resources']})
    def test_glossary_reference_and_type_edges(self):
        self.assertIn(['term:skill','defines','type:Skill'],self.graph['edges'])
        self.assertIn(['term:read-only','related_to','role:figma-auditor'],self.graph['edges'])
    def test_glossary_does_not_expand_permissions_or_track(self):
        before=o.query(self.graph,'web','')
        after=o.query(self.graph,'web','chỉ đọc')
        self.assertEqual(after['mandatory_sources'],before['mandatory_sources'])
        self.assertEqual(after['roles'],before['roles'])
        self.assertEqual(after['default_ui_skills'],before['default_ui_skills'])
    def test_unknown_glossary_term(self):
        self.assertEqual(o.query(self.graph,'figma','unknown glossary subject')['glossary_terms'],[])
    def test_glossary_rejects_ambiguous_alias(self):
        import json
        data=json.loads((o.ROOT/'ontology/glossary.json').read_text())
        data['terms'][1]['aliases'].append(data['terms'][0]['label'])
        with self.assertRaises(AssertionError):o.glossary.validate_terms(data,o.ROOT)
    def test_glossary_rejects_missing_source(self):
        import json
        data=json.loads((o.ROOT/'ontology/glossary.json').read_text())
        data['terms'][0]['sources']=['missing-file.md']
        with self.assertRaises(AssertionError):o.glossary.validate_terms(data,o.ROOT)
    def test_glossary_rejects_unknown_reference(self):
        import json
        from unittest.mock import patch
        data=json.loads((o.ROOT/'ontology/glossary.json').read_text())
        data['terms'][0]['related_nodes']=['policy:missing']
        with patch.object(o.glossary.json,'loads',return_value=data):
            with self.assertRaises(AssertionError):o.glossary.extend_graph(o.ROOT,list(self.graph['nodes']),[])
    def test_glossary_render_is_current(self):
        self.assertEqual((o.ROOT/'GLOSSARY.md').read_text(),o.glossary.render(self.graph))
