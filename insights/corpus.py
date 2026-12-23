"""Load interviews, split into passages, BM25 search, and quote verification."""
import json, math, re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "interviews.json"
STOP = set("a an the and or of to in on for is are was were it this that we our i my me you they at by with as be but not so do does did have has had how what who which from about".split())

def tokens(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words if w not in STOP]

def load(path=DATA):
    raw = json.loads(Path(path).read_text())
    passages = []
    for it in raw["interviews"]:
        for i, ans in enumerate(it["answers"], 1):
            passages.append({"id": f"{it['id']}-{i}", "interview": it["id"], "role": it["role"], "text": ans})
    return raw["interviews"], passages

class BM25:
    def __init__(self, passages, k1=1.5, b=0.75):
        self.p, self.k1, self.b = passages, k1, b
        self.docs = [tokens(p["text"] + " " + p["role"]) for p in passages]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query, k=5):
        q = tokens(query)
        scores = []
        for p, d in zip(self.p, self.docs):
            tf = Counter(d)
            s = sum(self.idf.get(t, 0) * tf[t] * (self.k1 + 1) /
                    (tf[t] + self.k1 * (1 - self.b + self.b * len(d) / self.avg)) for t in q)
            if s > 0:
                scores.append((s, p))
        scores.sort(key=lambda x: -x[0])
        return [dict(p, score=round(s, 3)) for s, p in scores[:k]]

def keyword_baseline(passages, query, k=5):
    """Simple baseline: count shared words, no weighting."""
    q = set(tokens(query))
    hits = [(len(q & set(tokens(p["text"]))), p) for p in passages]
    hits = [h for h in hits if h[0] > 0]
    hits.sort(key=lambda x: -x[0])
    return [p for _, p in hits[:k]]

def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()

def verify_quote(passages, interview_id, quote):
    """Assurance check: a quote counts only if it appears word for word in that interview."""
    nq = _norm(quote)
    if len(nq.split()) < 3:
        return {"verified": False, "reason": "quote too short to check"}
    for p in passages:
        if p["interview"] == interview_id and nq in _norm(p["text"]):
            return {"verified": True, "passage_id": p["id"]}
    return {"verified": False, "reason": f"not found word for word in {interview_id}"}
