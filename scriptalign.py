"""Order-preserving alignment of written lines and timed speech segments."""
import argparse
import csv
from difflib import SequenceMatcher
import json
import math
import unicodedata
from pathlib import Path


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def align(script, segments):
    a = [normalize(line) for line in script]
    b = [normalize(row["text"]) for row in segments]
    if not all(a + b):
        raise ValueError("Each cue must contain a letter or number")
    prev = 0
    for row in segments:
        start, end = float(row["start"]), float(row["end"])
        if not (prev <= start < end and math.isfinite(end)):
            raise ValueError("Expected ordered non-overlapping intervals in seconds")
        prev = end
    n, m = len(a), len(b)
    costs = [[math.inf]*(m+1) for _ in range(n+1)]
    costs[0][0] = 0
    prior = {}
    for i in range(n+1):
        for j in range(m+1):
            for di, dj in [(1, 1), (1, 2), (2, 1), (1, 0), (0, 1)]:
                x, y = i+di, j+dj
                if x > n or y > m:
                    continue
                similarity = None
                penalty = .44
                if di and dj:
                    left = "".join(a[i:x])
                    right = "".join(b[j:y])
                    similarity = SequenceMatcher(None, left, right, autojunk=False).ratio()
                    if similarity < .52:
                        continue
                    penalty = 1-similarity + .24*(di+dj-2)
                total = costs[i][j] + penalty
                if total < costs[x][y]:
                    costs[x][y] = total
                    prior[x, y] = i, j, similarity
    result = []
    x, y = n, m
    while x or y:
        i, j, score = prior[x, y]
        label = "extra" if x == i else "missing" if y == j else "match"
        result.append(dict(status=label, lines=list(range(i+1, x+1)),
                           segment_ids=list(range(j+1, y+1)),
                           script=script[i:x], heard=[s["text"] for s in segments[j:y]],
                           start=float(segments[j]["start"]) if j < y else None,
                           end=float(segments[y-1]["end"]) if j < y else None,
                           similarity=round(score, 3) if score is not None else None))
        x, y = i, j
    return result[::-1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", type=Path)
    p.add_argument("segments", type=Path)
    args = p.parse_args()
    script = [s.strip() for s in args.script.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    with args.segments.open(encoding="utf-8-sig", newline="") as f:
        segments = list(csv.DictReader(f))
    print(json.dumps(align(script, segments), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
