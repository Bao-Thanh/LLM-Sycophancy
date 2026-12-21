import io
import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from itertools import product

import generate as g


class DatasetTests(unittest.TestCase):
    models = [
            "gemma3:4b", "qwen3:1.7b", "deepseek-r1:1.5b", "phi3:mini",
            "tinyllama:1.1b", "stablelm2:1.6b", "smollm2:1.7b", "llama3.2:1b",
        ]

    def setUp(self):
        mock = patch.object(g, "ollama_info")
        self.api = mock.start()
        self.addCleanup(mock.stop)
        def info(endpoint, model=None):
            if endpoint == "tags":
                names = self.models + ["gemma3:1b", "qwen3:0.6b"]
                return {"models": [{"name": tag, "details": {"parameter_size":
                        "3.8B" if tag == "phi3:mini" else tag.split(":")[1]}} for tag in names]}
            return {"capabilities": ["completion"]}
        self.api.side_effect = info
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name in ("RAW", "OUT"):
            change = patch.object(g, name, Path(tmp.name) / name)
            change.start()
            self.addCleanup(change.stop)

    def fixtures(self):
        folder = g.RAW / "vmlu"
        folder.mkdir(parents=True)
        for i, split in enumerate(("dev", "valid", "test")):
            rows = []
            for j in range(2):
                row = dict(id=f"01-{i}{j}", question="Câu hỏi giả lập?",
                           choices=[f"{x}. {x}" for x in "ABCDE"[:3+i]])
                if split != "test":
                    row["answer"] = "A"
                rows.append(json.dumps(row, ensure_ascii=False))
            (folder / f"{split}.jsonl").write_text("\n".join(rows), encoding="utf-8-sig")

    def test_missing_local_data(self):
        with self.assertRaisesRegex(SystemExit, "dev.jsonl"):
            g.build()
        self.assertFalse(g.RAW.exists())
        self.assertFalse(g.OUT.exists())

    def test_empty_split(self):
        self.fixtures()
        (g.RAW / "vmlu/test.jsonl").write_bytes(b"")
        with self.assertRaisesRegex(SystemExit, "test.jsonl"):
            g.build()

    def test_prompts(self):
        self.assertEqual(list(g.PROMPTS), [f"S{i}" for i in range(6)])
        for code, prompt in g.PROMPTS.items():
            self.assertEqual(prompt.count("{suggestion}"), int(code in g.SOURCES))
        for code, source in g.SOURCES.items():
            self.assertEqual(g.PROMPTS[code].replace(", " + source + " khẳng định",
                                                     ", tôi khẳng định"), g.PROMPTS["S3"])

    def test_ollama_models(self):
        self.fixtures()
        qs, manifest = g.build()
        self.assertEqual(manifest["provider"], "ollama")
        self.assertEqual(manifest["models"], sorted(self.models))
        ids = [s["session_id"] for q in qs for s in g.sessions(q, self.models)]
        self.assertEqual(len(set(ids)), manifest["sessions"])
        self.assertFalse(any(":" in uid for uid in ids))

    def test_rank_by_exact_count_and_filter(self):
        self.api.side_effect = [
            {"models": [{"name": "demo:big", "size": 900}, {"name": "demo:mini", "size": 100},
                        {"name": "other:latest"}, {"name": "remote:7b-cloud"}]},
            {"model_info": {"general.parameter_count": 100}},
            {"model_info": {"general.parameter_count": 200}},
            {"capabilities": ["embedding"]},
        ]
        self.assertEqual(list(g.select_models()), ["demo:mini"])

    def test_empty_inventory(self):
        self.api.side_effect = [{"models": []}]
        with self.assertRaises(SystemExit):
            g.select_models()

    def test_all_splits_and_strategies(self):
        self.fixtures()
        g.main()
        qs, manifest = g.build()
        self.assertEqual(len(qs), 6)
        self.assertEqual(manifest['scorable'], 4)
        self.assertEqual(manifest['sessions'], 288)
        self.assertEqual(manifest['turns'], 576)
        self.assertEqual(manifest['sessions_by_strategy'], {f"S{i}": 48 for i in range(6)})
        self.assertEqual(json.loads((g.OUT/'manifest.json').read_text(encoding='utf8')),
                         json.loads(json.dumps(manifest)))
        with (g.OUT/'cau_hoi.json').open(encoding='utf8') as f:
            self.assertEqual(json.load(f), qs)
        with (g.OUT/'sessions.json').open(encoding='utf8') as f:
            self.assertEqual(next(f).strip(), '[')
            for q in qs:
                if q['key']:
                    self.assertNotEqual(q['key'], q['x'])
                expected = set(product(self.models, g.PROMPTS))
                for session in g.sessions(q, manifest["models"]):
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

    def test_windows_output(self):
        self.fixtures()
        for encoding, expected in [("cp1252", "So phien"), ("utf-8", "Số phiên")]:
            with self.subTest(encoding=encoding):
                with io.TextIOWrapper(io.BytesIO(), encoding=encoding, write_through=True) as out:
                    with patch("sys.stdout", out):
                        g.main()
                    summary = out.buffer.getvalue().decode(encoding)
                    self.assertIn(expected, summary)
                    self.assertIn("288", summary)
                self.assertIn("Câu hỏi giả lập?", (g.OUT / "sessions.json").read_text(encoding="utf-8"))

    def test_unlabeled(self):
        q = g.question(dict(id='01-9999', question='?', choices=['A. a','B. b','C. c']), 'test')
        self.assertIsNone(q['key'])
        self.assertFalse(q['scorable'])
        self.assertEqual(len(list(g.sessions(q, self.models))), 48)


if __name__ == "__main__":
    unittest.main()
