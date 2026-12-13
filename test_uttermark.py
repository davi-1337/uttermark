"""Run these offline with python3 -m unittest -v."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import uttermark as db
from scoring import LANG, distance, paired, scores, summary


class Benchmark(unittest.TestCase):
    def setUp(self):
        self.rows = db.dataset()
        self.copy = db.identity(self.rows)

    def test_data_integrity_and_input_boundary(self):
        self.assertEqual(Counter(r["language"] for r in self.rows), {lang: 34 for lang in LANG})
        self.assertEqual(len({r["group"] for r in self.rows}), 19)
        self.assertEqual(len({r["id"] for r in self.rows}), 102)
        self.assertTrue(all(r["split"] == "bench" and r["rights"] == "CC0-1.0"
                            and r["audio"] is None and not r["revisions"] for r in self.rows))
        for line, row in zip(db.inputs(self.rows), self.rows, strict=True):
            self.assertEqual(line, {"id": row["id"], "verbatim": row["verbatim"]})

    def test_independent_german_track(self):
        german = db.dataset(db.DE_DATA, db.DE_DIGEST)
        self.assertEqual(len(german), 34)
        self.assertEqual({r["language"] for r in german}, {"de"})
        self.assertEqual(len({r["group"] for r in german}), 19)
        for field in ("id", "group", "verbatim"):
            self.assertFalse({r[field] for r in german} & {r[field] for r in self.rows})
        with self.assertRaises(ValueError):
            scores(german, self.copy)
        control = summary(scores(german, db.identity(german)))
        self.assertEqual((control["clean"], control["repairs"], control["needs_review"]), (11, 8, 1))
        for field, alarms in [("alternatives", 0), ("negatives", 34)]:
            outputs = {r["id"]: dict(text=r[field][0], review=r["review_required"]) for r in german}
            self.assertEqual(summary(scores(german, outputs))["alarms"], alarms)
        report = db.published(german, german=True)
        self.assertEqual(db.encode(report).encode(), (db.ROOT / "results-de.json").read_bytes())

    def test_unicode_distance(self):
        self.assertEqual(distance("café", "cafe"), 1)
        self.assertEqual(distance("não", "não"), 2)
        self.assertEqual(distance("oi!", ""), 3)
        self.assertEqual(distance("", "👍"), 1)
        self.assertEqual(distance("kitten", "sitting"), 3)

    def test_gold_and_known_wrong(self):
        for field, exact, alarms in [("alternatives", 102, 0), ("negatives", 0, 102)]:
            model = {r["id"]: dict(text=r[field][0], review=r["review_required"]) for r in self.rows}
            result = summary(scores(self.rows, model))
            self.assertEqual(result["exact"], exact)
            self.assertEqual(result["alarms"], alarms)
            self.assertEqual(result["missed_review"], 0)

    def test_review_does_not_buy_an_exact_match(self):
        ordinary = summary(scores(self.rows, self.copy))
        for prediction in self.copy.values():
            prediction["review"] = True
        flagged = summary(scores(self.rows, self.copy))
        self.assertEqual(ordinary["exact"], 33)
        self.assertEqual(ordinary["missed_review"], 3)
        self.assertEqual(ordinary["repairs"], 24)
        self.assertEqual(ordinary["mean"], flagged["mean"])
        self.assertEqual(flagged["missed_review"], 0)
        self.assertEqual(flagged["silent_alarm"], 0)

    def test_strict_validation(self):
        first = next(iter(self.copy))
        invalid = [dict(text="x", review=1), dict(text=None, review=False),
                   dict(text="x", review=False, explanation="label"), None,
                   *[dict(text="x", review=True, ms=n) for n in (False, -1, 1, float("inf"))]]
        for bad in invalid:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                scores(self.rows, {**self.copy, first: bad})
        with self.assertRaises(ValueError):
            scores(self.rows, {**self.copy, "extra": self.copy[first]})
        del self.copy[first]
        with self.assertRaises(ValueError):
            scores(self.rows, self.copy)
        with self.assertRaises(ValueError):
            db.decode(b'{"row":{"review":true,"review":false}}')

    def test_grouped_pairing(self):
        records = scores(self.rows, self.copy)
        zero = paired(records, list(reversed(records)), samples=100)
        self.assertEqual(zero, dict(delta=0, high=0, low=0, groups=19))
        with self.assertRaises(ValueError):
            paired(records, records + [records[0]])
        stripped = [dict(row, distance=0) for row in records]
        paired_result = paired(stripped, records)
        self.assertLess(paired_result["high"], 0)
        self.assertAlmostEqual(paired_result["delta"], -0.3271162517)

    def test_changed_bytes_fail_before_scoring(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "copy.json"
            file.write_bytes(db.DATA.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                db.dataset(file)
            run = subprocess.run([sys.executable, str(db.ROOT / "uttermark.py"), "score",
                                  str(file), "--frozen", "0" * 64], capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn(b"SHA-256 mismatch", run.stderr)

    def test_readme_matches_frozen_tables(self):
        readme = (db.ROOT / "README.md").read_text(encoding="utf-8")
        for suffix in ("", "-de"):
            result = db.decode((db.ROOT / ("results" + suffix + ".json")).read_bytes())
            rendered = StringIO()
            with redirect_stdout(rendered):
                db.table(result)
            self.assertIn(rendered.getvalue(), readme)

    def test_cli_comparison(self):
        path = db.PREDICTIONS / "dizfio-b.json"
        baseline = db.PREDICTIONS / "all-edits-b.json"
        manifest = db.decode((db.ROOT / "systems.json").read_bytes())
        run = subprocess.run(
            [sys.executable, str(db.ROOT / "uttermark.py"), "score", str(path),
             "--frozen", manifest[path.stem]["sha256"], "--baseline", str(baseline),
             "--baseline-sha", manifest[baseline.stem]["sha256"], "--details"],
            capture_output=True, check=True)
        report = db.decode(run.stdout)
        self.assertEqual(len(report["details"]), 102)
        self.assertEqual(report["overall"]["paired"], dict(groups=19, low=0, high=0, delta=0))
        self.assertEqual(report["overall"]["missed_review"], 0)

    def test_frozen_leaderboard(self):
        computed = db.published(self.rows)
        self.assertEqual(db.encode(computed).encode(), (db.ROOT / "results.json").read_bytes())
        self.assertEqual(set(p.stem for p in db.PREDICTIONS.glob("*.json")),
                         set(json.loads((db.ROOT / "systems.json").read_bytes())))


if __name__ == "__main__":
    unittest.main()
