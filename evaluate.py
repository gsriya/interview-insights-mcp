"""Evaluate retrieval (BM25 vs keyword baseline) and the quote-verification guard."""
import json
from insights.corpus import load, BM25, keyword_baseline, verify_quote

_, passages = load()
bm25 = BM25(passages)
qs = json.load(open("data/eval_questions.json"))

def metrics(results_fn, k=3):
    rec = mrr = 0
    for item in qs:
        ids = [p["id"] for p in results_fn(item["q"])]
        rel = set(item["relevant"])
        rec += len(rel & set(ids[:k])) / len(rel)
        rank = next((i + 1 for i, x in enumerate(ids) if x in rel), None)
        mrr += 1 / rank if rank else 0
    return rec / len(qs), mrr / len(qs)

print(f"Retrieval on {len(qs)} labelled questions ({len(passages)} passages):")
for name, fn in [("keyword baseline", lambda q: keyword_baseline(passages, q, 10)),
                 ("BM25", lambda q: bm25.search(q, 10))]:
    r, m = metrics(fn)
    print(f"  {name:<17} Recall@3 {r:.2f}   MRR {m:.2f}")

print("\nMisses for BM25 (relevant passage not in top 3):")
for item in qs:
    top = [p["id"] for p in bm25.search(item["q"], 3)]
    miss = [r for r in item["relevant"] if r not in top]
    if miss:
        print(f"  {item['q'][:50]:<50} missed {miss}")

cases = [
    ("INT02", "the broker fee was hidden in the unit rate", True),
    ("INT04", "The standing charge alone is more than I used to pay", True),
    ("INT02", "the broker fee was completely hidden", False),       # altered wording
    ("INT01", "the broker fee was hidden in the unit rate", False),  # wrong interviewee
    ("INT05", "members were angry about the surcharge", False),      # opposite of what was said
    ("INT03", "solar panels cover half of our use", False),          # wrong number
]
ok = sum(verify_quote(passages, i, q)["verified"] == want for i, q, want in cases)
print(f"\nQuote verification: {ok}/{len(cases)} cases handled correctly (real quotes accepted, altered/misattributed rejected)")
