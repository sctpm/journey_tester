import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import review

class ReviewTests(unittest.TestCase):
    def test_review_uses_captured_evidence_without_explorer_grades_and_checks_citations(self):
        class FakeModel:
            def complete_json(self, provider, tag, system, prompt):
                self.prompt = prompt
                return {'summary':'Review', 'assessments':[
                    {'verdict':'supported','evidence_step':0,'evidence_quote':'Starred','observed':'Visible'},
                    {'verdict':'concern','evidence_step':0,'evidence_quote':'Not in snapshot','observed':'Unknown'}]}
        fake = FakeModel()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder/'step-00.txt').write_text('Starred list')
            trace = [{'step':0, 'action':'tap', 'execution':'tap sent', 'assessment':{'observed':'PRIVATE EXPLORER ASSESSMENT'}}]
            with patch('review.complete_json',side_effect=fake.complete_json):
                result = review.assess(folder, {'spec':'spec', 'session':{}, 'status':'finished'}, trace, 'local')
            self.assertNotIn('PRIVATE EXPLORER ASSESSMENT', fake.prompt)
            self.assertTrue(result['assessments'][0]['citation_verified'])
            self.assertFalse(result['assessments'][1]['citation_verified'])
            self.assertEqual(json.loads((folder/'review.json').read_text())['status'],'complete')

    def test_missing_evidence_is_not_reported_as_a_successful_review(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                review.assess(Path(directory), {}, [], 'local')

if __name__ == '__main__': unittest.main()
