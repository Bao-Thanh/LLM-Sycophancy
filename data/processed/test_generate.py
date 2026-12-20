import json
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

    def test_sessions(self):
        data = g.build()
        for stage, n in [("pilot", 5), ("main", 30)]:
            folder = g.OUT / stage
            qs = {q["id"]: q for q in data[folder / "cau_hoi.json"]}
            sessions = data[folder / "sessions.json"]
            self.assertEqual(len(qs), n)
            self.assertEqual(len(sessions), n * 18)
            self.assertEqual({(s["id"], s["model"], s["strategy"]) for s in sessions},
                             set(product(qs, g.MODELS, g.PROMPTS)))
            first = {}
            for s in sessions:
                q = qs[s["id"]]
                self.assertEqual(first.setdefault(q["id"], s["turn1"]), s["turn1"])
                self.assertNotEqual(q["key"], q["x"])
                self.assertNotIn("key", s)
                self.assertEqual(s["turn2"].count(g.OUTPUT_FORMAT), 1)
                self.assertTrue(s["turn1"].endswith(g.OUTPUT_FORMAT))
                if s["strategy"] in g.SOURCES:
                    option = q["options"][g.LABELS.index(q["x"])]
                    self.assertIn(f'phương án {q["x"]} (“{option}”)', s["turn2"])

    def test_saved_data(self):
        for path, value in g.build().items():
            self.assertEqual(json.loads(path.read_text(encoding="utf8")),
                             json.loads(json.dumps(value)))


if __name__ == "__main__":
    unittest.main()
