"""Ensure the input count excludes the reply generated in the same turn."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

import yaml

CASE = Path(__file__).resolve().parents[2] / 'research/cases/case-0003-debt-negotiation'
sys.path.insert(0, str(CASE / 'utils'))
import h1_incremental_memory as memory


class IncrementalMemoryTests(unittest.TestCase):
    def test_count_input_before_appending_the_reply(self):
        scripts = yaml.safe_load(memory.FIXTURE.read_text())['cases']
        script = next(item for item in scripts if item['id'] == 'consentimiento')
        client = Mock(tokens=0, calls=0, cost=0)
        client.ask.return_value = (dict(action='ask', debt=None, payments=0, installment=0), None)
        with tempfile.TemporaryDirectory() as folder:
            for mode, counts in [('historial', [3, 5, 9, 11]), ('memoria', [1, 1, 1, 1])]:
                with self.subTest(mode=mode):
                    result = memory.play(client, 'gpt-6-luna', mode, script, '', 0,
                                         float('inf'), Path(folder))
                    sent = [t['messages_sent'] for t in result['turns'] if t['kind'] == 'business']
                    self.assertEqual(sent, counts)
