"""Clean the Invent output: keep only the first user message, drop unusable or leaking rows."""
import csv, difflib, json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from checks import PHONE, hinglish

ROLE = re.compile(r"\b(user|assistant|human|ai|bot)\s*:", re.I)


def first_user(text):
    m = ROLE.match(text.strip())
    if m:
        text = text.strip()[m.end():]
    return re.sub(r"\s+", " ", ROLE.split(text)[0]).strip().strip('"').strip()


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def close(a, b):
    wa, wb = words(a), words(b)
    return len(wa & wb) / max(1, len(wa | wb)) >= 0.5 or difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio() >= 0.8


rows = [json.loads(l) for l in (ROOT / "data/raw/seed_invent_500.jsonl").open()]
test = [json.loads(l)["prompt"] for l in (ROOT / "eval/eval_set.jsonl").open()]
kept, why = [], Counter()
for r in rows:
    raw = r["enhanced_prompt"]
    p, c = first_user(raw), r["enhanced_completion"].strip()
    why["rows with role markers or embedded answers"] += bool(ROLE.search(raw))
    if len(p) < 15: why["dropped: too short"] += 1
    elif not hinglish(p): why["dropped: prompt not Hinglish"] += 1
    elif PHONE.search(p): why["dropped: phone number in prompt"] += 1
    elif any(close(p, t) for t in test): why["dropped: close to a test question"] += 1
    elif any(close(p, k[0]) for k in kept): why["dropped: near duplicate"] += 1
    else: kept.append((p, c))
with (ROOT / "data/seed_clean.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt", "completion"]); w.writerows(kept)
print(len(rows), "->", len(kept)); [print(" ", k, v) for k, v in why.items()]
