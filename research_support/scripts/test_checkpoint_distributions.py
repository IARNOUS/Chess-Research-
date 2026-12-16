"""Small synthetic integrity test for checkpoint_distributions.py."""
import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from checkpoint_distributions import read_counts, distribution


class CheckpointDistributionTests(unittest.TestCase):
    def test_counts_and_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            part = root / "part-000000"
            part.mkdir()
            rows = {
                "counts.csv.gz": "stage,count\nall,12\ngap_lt_400,10\n",
                "hist.csv.gz": ("rating,gap,equal,termination,result,plies,count,gap_sum\n"
                               "800,0,1,board,1-0,20,4,0\n"
                               "850,50,0,board,1-0,40,3,150\n"
                               "850,-75,0,board,1-0,60,3,-210\n"
                               "850,50,0,clock,1-0,20,2,100\n")
            }
            hashes = {}
            for name, content in rows.items():
                with gzip.open(part / name, "wt") as f:
                    f.write(content)
                hashes[name] = hashlib.sha256((part / name).read_bytes()).hexdigest()
            (root / "complete.json").write_text(json.dumps({"parts": 1, "total": 12}))
            (part / "manifest.json").write_text(json.dumps({
                "index": 0, "start": 0, "end": 12, "files": hashes
            }))
            hist, _, n = read_counts(root)
            self.assertEqual(n, 10)
            self.assertEqual(hist["near_equal", 800][20], 4)
            self.assertEqual(hist["favorite", 800][40], 3)
            self.assertEqual(hist["upset", 800][60], 3)
            self.assertAlmostEqual(distribution(hist["all", 800])[2].sum(), 1)
            (part / "hist.csv.gz").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
                read_counts(root)


if __name__ == "__main__":
    unittest.main()
