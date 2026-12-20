import json
import gzip
import unittest
from itertools import product

import generate as g


class DatasetTests(unittest.TestCase):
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
        with gzip.open(g.OUT/'cau_hoi.json.gz', 'rt', encoding='utf8') as f:
            self.assertEqual(json.load(f), qs)
        with gzip.open(g.OUT/'sessions.json.gz', 'rt', encoding='utf8') as f:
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
