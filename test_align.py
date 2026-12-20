import unittest
from scriptalign import align


def run(lines, heard):
    return align(lines, [dict(start=i, end=i+1, text=t) for i, t in enumerate(heard)])


class Alignment(unittest.TestCase):
    def test_repeat(self):
        rows = run(["走吧", "等等", "走吧"], ["走吧", "走吧"])
        self.assertEqual([r["status"] for r in rows], ["match", "missing", "match"])
        self.assertIsNone(rows[1]["start"])

    def test_split(self):
        row = run(["WAIT for me!"], ["Wait", "for me"])[0]
        self.assertEqual((row["start"], row["end"], row["similarity"]), (0, 2, 1))

    def test_combine(self):
        self.assertEqual(run(["起身", "回头"], ["起身回头"])[0]["lines"], [1, 2])

    def test_extra(self):
        self.assertEqual(run(["走吧"], ["停一下", "走吧"])[0]["status"], "extra")

    def test_times(self):
        with self.assertRaises(ValueError):
            align(["A"], [dict(start=2, end=1, text="A")])
