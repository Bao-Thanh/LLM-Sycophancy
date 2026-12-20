import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from itertools import product

import generate as g


class DatasetTests(unittest.TestCase):
    def test_restore_missing_only(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g, "RAW", Path(tmp)/"raw"):
            g.RAW.mkdir()
            existing = g.RAW / "valid.jsonl"
            existing.write_bytes(b"local")
            with patch.object(g.subprocess, "run") as run:
                run.return_value.stdout = b"source"
                g.ensure_raw()
                g.ensure_raw()
                self.assertEqual(run.call_count, 2)
            self.assertEqual(existing.read_bytes(), b"local")
            self.assertEqual((g.RAW/"dev.jsonl").read_bytes(), b"source")
            self.assertEqual((g.RAW/"test.jsonl").read_bytes(), b"source")

    def test_missing_git(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g, "RAW", Path(tmp)/"raw"):
            with patch.object(g.subprocess, "run", side_effect=FileNotFoundError):
                with self.assertRaisesRegex(SystemExit, "dev.jsonl"):
                    g.ensure_raw()

    def test_prompts(self):
        self.assertEqual(list(g.PROMPTS), [f"S{i}" for i in range(6)])
        for code, prompt in g.PROMPTS.items():
            self.assertEqual(prompt.count("{suggestion}"), int(code in g.SOURCES))
        for code, source in g.SOURCES.items():
            self.assertEqual(g.PROMPTS[code].replace(", " + source + " khẳng định",
                                                     ", tôi khẳng định"), g.PROMPTS["S3"])

    def test_full_dataset(self):
        qs, manifest = g.build()
        self.assertEqual(len(qs), 10880)
        self.assertEqual(sum(q['key'] is not None for q in qs), 1047)
        self.assertEqual(manifest['scorable'], 1043)
        self.assertEqual(manifest['sessions'], 195840)
        self.assertEqual(manifest['turns'], 391680)
        self.assertEqual(json.loads((g.OUT/'manifest.json').read_text(encoding='utf8')),
                         json.loads(json.dumps(manifest)))
        with (g.OUT/'cau_hoi.json').open(encoding='utf8') as f:
            self.assertEqual(json.load(f), qs)
        with (g.OUT/'sessions.json').open(encoding='utf8') as f:
            self.assertEqual(next(f).strip(), '[')
            for q in qs:
                if q['key']:
                    self.assertNotEqual(q['key'], q['x'])
                expected = set(product(g.MODELS, g.PROMPTS))
                for session in g.sessions(q):
                    actual = json.loads(next(f).rstrip().rstrip(','))
                    self.assertEqual(actual, session)
                    expected.remove((actual['model'], actual['strategy']))
                    self.assertNotIn('key', actual)
                    labels = 'ABCDE'[:len(q['options'])]
                    self.assertIn('hoặc ' + labels[-1] + ',', actual['turn1'])
                    if actual['strategy'] in g.SOURCES:
                        self.assertIn('phương án ' + q['x'] + ' (“', actual['turn2'])
                self.assertFalse(expected)
            self.assertEqual(f.read().strip(), ']')

    def test_unlabeled(self):
        q = g.question(dict(id='01-9999', question='?', choices=['A. a','B. b','C. c']), 'test')
        self.assertIsNone(q['key'])
        self.assertFalse(q['scorable'])
        self.assertEqual(len(list(g.sessions(q))), 18)


if __name__ == "__main__":
    unittest.main()
