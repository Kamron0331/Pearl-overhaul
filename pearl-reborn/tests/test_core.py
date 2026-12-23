import tempfile
import unittest
import zipfile
from pathlib import Path

from pearl_reborn.engine import Action, MacroEngine
from pearl_reborn.audit import audit

class CoreTests(unittest.TestCase):
    def test_action_validation(self):
        self.assertEqual(Action('click', 12, 34).x, 12)
        with self.assertRaises(ValueError):
            Action('shell', 0, 0)
        with self.assertRaises(ValueError):
            Action('click', 0, 0, 'side')
        with self.assertRaises(ValueError):
            Action('move', 0, 0, delay=-1)

    def test_empty_macro_is_rejected(self):
        messages = []
        MacroEngine(messages.append).start([], 1)
        self.assertTrue(messages)

    def test_read_only_zip_audit(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'sample.zip'
            report = Path(folder) / 'report.txt'
            with zipfile.ZipFile(archive, 'w') as zf:
                zf.writestr('sample.txt', 'Pearl KeyAuth license OCR')
            self.assertEqual(audit(archive, report), 1)
            self.assertIn('KeyAuth', report.read_text(encoding='utf-8'))

if __name__ == '__main__':
    unittest.main()
