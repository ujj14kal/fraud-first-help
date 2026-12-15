"""Score one or more answers files: python3 eval/score_baseline.py <answers.jsonl> ...
Compare two models question by question: add --compare "modelA/mode" "modelB/mode"
"""
import collections, json, math, statistics as st, sys
from checks import check, verdict

args = sys.argv[1:]
pair = None
if "--compare" in args:
    i = args.index("--compare"); pair = args[i + 1:i + 3]; args = args[:i]
rows = {}
for path in args:
    for r in map(json.loads, open(path)):
        rows[f"{r['model']}/{r['mode']}", r["id"]] = r


def result(r):
    a = r.get("answer") or ""
    return {**check(a, r["situation"], r.get("lang", "hinglish")), **verdict(a, r["situation"], r["id"])}


by = collections.defaultdict(dict)
for (name, qid), r in rows.items():
    by[name][qid] = r
for name, rs in by.items():
    full = collections.defaultdict(list); each = collections.defaultdict(list)
    for r in rs.values():
        x = result(r); ok = all(x.values())
        for k in ("ALL", r.get("lang", "hinglish"), r["situation"]): full[k].append(ok)
        for k, v in x.items(): each["language" if k == "hinglish" else k].append(v)
    words = [len((r.get("answer") or "").split()) for r in rs.values()]
    print(f"\n{name}: {len(rs)} answers, median {st.median(words):.0f} words, empty {sum(w == 0 for w in words)}, cut off {sum(r.get('done_reason') == 'length' for r in rs.values())}")
    print("  passed everything:", ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in full.items()))
    print("  each check:       ", ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in each.items()))
if pair:
    a, b = (by[p] for p in pair)
    assert a.keys() == b.keys(), "the two models answered different questions"
    A, B = ({q: all(result(r).values()) for q, r in m.items()} for m in (a, b))
    up, down = sum(B[q] and not A[q] for q in A), sum(A[q] and not B[q] for q in A)
    n = up + down
    p = min(1, 2 * sum(math.comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1
    print(f"\n{pair[0]} {sum(A.values())}/{len(A)}  ->  {pair[1]} {sum(B.values())}/{len(B)}: newly right {up}, newly wrong {down}, chance of this by luck {p:.4f}")
