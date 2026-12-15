"""Combine the three languages into data/train_v3.jsonl and check it against every test question."""
import json, random, re, sys
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from checks import language_ok
rows = [{**json.loads(l), "lang": lang} for lang, f in (("hinglish", "train"), ("hi", "train_hi"), ("en", "train_en"))
        for l in (ROOT / f"data/{f}.jsonl").open()]
words = lambda s: set(re.findall(r"[a-z0-9]+|[ऀ-ॿ]+", s.lower()))
test = [words(json.loads(l)["prompt"]) for l in (ROOT / "eval/questions_final.jsonl").open()]
overlap = max(len(w & t) / len(w | t) for r in rows for w in [words(r["prompt"])] for t in test)
assert overlap < 0.5, overlap
assert len({r["prompt"] for r in rows}) == len(rows), "duplicate questions"
for r in rows:
    if r["lang"] != "hinglish":
        assert language_ok(r["completion"], r["lang"]), r
random.Random(0).shuffle(rows)
with open(ROOT / "data/train_v3.jsonl", "w") as f:
    f.writelines(json.dumps({"prompt": r["prompt"], "completion": r["completion"]}, ensure_ascii=False) + "\n" for r in rows)
print(len(rows), {l: sum(r["lang"] == l for r in rows) for l in ("hinglish", "hi", "en")}, f"closest test question overlap {overlap:.2f}")
