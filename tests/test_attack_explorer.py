"""Checks for Unicode fidelity, untrusted message text, and stable review IDs."""
import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    "attack_explorer", Path(__file__).resolve().parents[1] / "code/attack_explorer.py")
explorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(explorer)


class ExplorerTests(unittest.TestCase):
    def write_csv(self, path, rows):
        with path.open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['model', 'edits', 'original', 'adversarial'])
            writer.writerows(rows)

    def test_unicode_and_html_escape(self):
        before, after, changes = explorer.highlighted('<free>', '<frее>')
        self.assertIn('&lt;', before)
        self.assertNotIn('<free>', before)
        self.assertIn('class="added"', after)
        self.assertIn('U+0435 CYRILLIC SMALL LETTER IE', changes[0]['after'])

    def test_build_roundtrip_and_stable_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory)/'input.csv', Path(directory)/'output.html'
            row = ['model', '2.0', 'A "prize",\nclaim now', '</script><img src=x> рrize']
            self.write_csv(source, [row, row])
            self.assertEqual(explorer.build(source, output), 1)
            first = explorer.load_examples(source)[0]
            page = output.read_text(encoding='utf-8')
            payload = page.split('<script id="examples" type="application/json">')[1].split('</script>')[0]
            self.assertEqual(json.loads(payload)[0]['adversarial'], row[3])
            self.assertNotIn('</script>', payload)
            self.write_csv(source, [['other', '1', 'old', 'new'], row])
            self.assertEqual(explorer.load_examples(source)[1]['id'], first['id'])
            with self.assertRaises(ValueError):
                explorer.build(source, source)

    def test_invalid_schema_and_edit_count(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/'input.csv'
            source.write_text('wrong,columns\nx,y\n', encoding='utf-8')
            with self.assertRaises(ValueError): explorer.load_examples(source)
            for value in ['nan', 'inf', '-1', '1.5', 'oops']:
                self.write_csv(source, [['model', value, 'old', 'new']])
                with self.assertRaises(ValueError): explorer.load_examples(source)


if __name__ == '__main__':
    unittest.main()
