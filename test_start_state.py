import unittest
from types import SimpleNamespace
from unittest.mock import patch

import tester

READY = '''@e1 Application "NewsReader"
  @e2 Button "Category, Category filter" val="World"
  @e3 Button "Language, Language filter" val="English"
  @e4 CollectionView "Search news articles"
    @e5 Cell
  @e6 Button "Headlines" [selected]
'''

class StartStateTests(unittest.TestCase):
    def test_requires_defaults_loaded_and_headlines_selected(self):
        self.assertTrue(tester.default_screen_ready(READY))
        for old, new in [('World', 'Science'), ('English', 'French'), ('[selected]', ''), ('@e5 Cell', '')]:
            with self.subTest(change=old):
                self.assertFalse(tester.default_screen_ready(READY.replace(old, new)))

    def test_relaunches_and_waits_for_loaded_default(self):
        opts = SimpleNamespace(developer_dir='/Xcode', udid='device', bundle='app')
        with patch('tester.subprocess.run') as run, patch('tester.agent', side_effect=['(foreground)', READY.replace('@e5 Cell', ''), '(foreground)', READY]), patch('tester.time.sleep'):
            tester.prepare_start_state(opts)
        self.assertEqual(run.call_args.args[0], ['xcrun', 'simctl', 'launch', '--terminate-running-process', 'device', 'app'])

    def test_timeout_stops_before_exploration(self):
        opts = SimpleNamespace(developer_dir='/Xcode', udid='device', bundle='app')
        with patch('tester.subprocess.run'), patch('tester.agent', return_value='not foreground'), patch('tester.time.monotonic', side_effect=[0, 31]):
            with self.assertRaisesRegex(RuntimeError, 'Default Headlines'):
                tester.prepare_start_state(opts)
