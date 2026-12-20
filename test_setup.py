import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class DriverSetupTests(unittest.TestCase):
    def test_missing_configuration_explains_both_variables(self):
        with patch.object(app, 'AGENT', ''), patch.object(app, 'DEVICE', ''):
            with self.assertRaisesRegex(ValueError, 'AGENT_IOS_BIN and AGENT_IOS_UDID'):
                app.validate_driver()

    def test_invalid_and_executable_driver(self):
        with tempfile.TemporaryDirectory() as tmp:
            driver = Path(tmp) / 'agent-ios'
            with patch.object(app, 'AGENT', str(driver)), patch.object(app, 'DEVICE', 'example'):
                with self.assertRaisesRegex(ValueError, 'executable agent-ios'):
                    app.validate_driver()
                driver.write_text('#!/bin/sh\n')
                driver.chmod(0o755)
                app.validate_driver()
