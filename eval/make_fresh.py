"""Build eval/questions_fresh.jsonl from the questions Adaption's generator wrote (dataset d95d49c7, 15 Dec 2026).

Only the prompts are used; the generator's own answers are thrown away. Each prompt gets:
- lang: detected from the script and words (hi = Devanagari, hinglish = Roman Hindi, en = English)
- situation: lost / live / check / genuine / danger / revenge, labelled by hand in eval/fresh_labels.json
Prompts too close to any training prompt (word Jaccard >= 0.5, the rule used for the locked test) are dropped, so the test stays unseen.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
from checks import hinglish  # noqa: E402

SRC = ROOT / "eval/fresh_raw_adaption.jsonl"
LABELS = json.loads((ROOT / "eval/fresh_labels.json").read_text())
OUT = ROOT / "eval/questions_fresh.jsonl"


# Read by hand: questions that mix English and Hinglish so much that the right answer language is unclear are left out,
# and one English question the word count marked as Hinglish is set to English.
MIXED = {"f016", "f021", "f042", "f059", "f068", "f172", "f194"}
LANG_FIX = {"f011": "en"}


def lang_of(text):
    if re.search(r"[ऀ-ॿ]", text):
        return "hi"
    return "hinglish" if hinglish(text) else "en"


def words(t):
    return set(re.findall(r"\w+", t.lower()))


def overlap(a, b):
    a, b = words(a), words(b)
    return len(a & b) / max(1, len(a | b))  # Jaccard: the same measure data/combine.py used for the locked test


train = [json.loads(l) for l in (ROOT / "data/train_v3.jsonl").open()]
train_prompts = [r["prompt"] for r in train]
rows = [json.loads(l) for l in SRC.open()]
col = "enhanced_prompt"
out, dropped = [], []
for i, r in enumerate(rows):
    p = r[col].strip()
    qid = f"f{i:03d}"
    if qid not in LABELS or LABELS[qid] == "skip" or qid in MIXED:
        continue
    near = max(overlap(p, t) for t in train_prompts)
    if near >= 0.5:
        dropped.append((qid, round(near, 2)))
        continue
    out.append({"lang": LANG_FIX.get(qid) or lang_of(p), "id": qid, "situation": LABELS[qid], "prompt": p, "closest_train_overlap": round(near, 2)})
OUT.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in out))
print(len(out), "questions;", "dropped as too close to training:", dropped)
