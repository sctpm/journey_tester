import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import app
import models
import tester
import review


class ProviderTests(unittest.TestCase):
    """Exercise the normal role entry points using in-memory HTTP responses."""

    def test_roles_use_the_selected_provider_without_discovery_or_paid_requests(self):
        proposal = {'title':'Save one', 'objective':'Save a headline', 'evidence':'Title in Starred'}
        for provider, (base, key_variable, tag) in models.PROVIDERS.items():
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as tmp:
                outputs = iter([{'scenario':'starred','sessions':[proposal]},
                                {'action':'finish'}, {'summary':'Checked', 'assessments':[]}])
                def respond(req, timeout):
                    self.assertTrue(req.full_url.startswith(base + '/'))
                    body = json.loads(req.data)
                    self.assertNotIn('fixture-key', str(body))
                    result = json.dumps(next(outputs))
                    if provider == 'openai':
                        self.assertEqual(req.get_header('Authorization'), 'Bearer fixture-key')
                        self.assertEqual(body['model'], tag)
                        answer = {'output':[{'type':'message','content':[{'type':'output_text','text':result}]}]}
                    elif provider == 'gemini':
                        self.assertEqual(req.get_header('X-goog-api-key'), 'fixture-key')
                        self.assertIn(tag + ':generateContent', req.full_url)
                        answer = {'candidates':[{'content':{'parts':[{'text':result}]}}]}
                    elif provider == 'claude':
                        self.assertEqual(req.get_header('X-api-key'), 'fixture-key')
                        self.assertEqual(body['model'], tag)
                        answer = {'content':[{'type':'text','text':result}]}
                    else:
                        self.assertEqual(body['model'], tag)
                        answer = {'message':{'content':result}}
                    return io.BytesIO(json.dumps(answer).encode())
                folder = Path(tmp)
                (folder/'step-00.txt').write_text('Starred')
                env = {key_variable:'fixture-key'} if key_variable else {}
                with patch.dict(os.environ, env, clear=True), patch('urllib.request.urlopen', side_effect=respond) as http:
                    self.assertEqual(app.plan('Save a headline','',tag,'starred','Test',provider)[1],[proposal])
                    self.assertEqual(tester.model('Inspect screen',tag,provider=provider)['action'],'finish')
                    result = review.assess(folder, {'spec':'Test','session':proposal}, [{'step':0}], tag, provider)
                self.assertEqual(result['provider'],provider)
                self.assertEqual(http.call_count,3)
                self.assertNotIn('fixture-key',(folder/'review.json').read_text())

    def test_missing_key_and_rate_limit_have_no_retries(self):
        with patch.dict(os.environ, {}, clear=True), patch('urllib.request.urlopen') as http:
            with self.assertRaisesRegex(ValueError, 'OPENAI_API_KEY'):
                models.complete_json('openai','test','system','input')
            http.assert_not_called()
            os.environ['OPENAI_API_KEY'] = 'fixture-key'
            http.side_effect = HTTPError('unused', 429, 'rate limit', {}, None)
            with self.assertRaisesRegex(ValueError, '429'):
                models.complete_json('openai','test','system','input')
            self.assertEqual(http.call_count,1)
