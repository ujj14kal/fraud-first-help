"""Filter a translated Adaption download. Usage: build_translated.py <download.jsonl> <en|hi> <out.jsonl>"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from checks import check, language_ok
path, lang, out = sys.argv[1:]


def words(s):
    return set(re.findall(r"[a-z0-9]+|[ऀ-ॿ]+", s.lower()))


def facts(s):
    """Helplines, amounts and the portal, which must survive translation."""
    s = s.translate(str.maketrans("०१२३४५६७८९", "0123456789")).replace(",", "").lower()
    return set(re.findall(r"(?<!\d)\d{3,}(?!\d)|cybercrime\.gov\.in", s))


def odd_letters(s):
    """Letters that are neither Latin nor Devanagari, such as stray Chinese characters."""
    return any(c.isalpha() and not re.match(r"[A-Za-zÀ-ÿऀ-ॿ]", c) for c in s)


def simple_hindi(s):
    """Replace a wrong or stiff word choice with what people say."""
    s = re.sub(r"(?:अभिस्वीकृति|स्वीकृति|पावती|एक्नॉलेजमेंट|रसीद) (?:संख्या|नंबर)(?: ?\([Aa]cknowledge?ment (?:[Nn]umber|[Nn]o\.?)\))?", "acknowledgement number", s)
    return s.replace("यादृच्छिक", "अनजान").replace("सहेजें", "सेव करें").replace("मेरा शेष शून्य", "मेरा बैलेंस ज़ीरो")


# Wrong advice in the Hinglish source, found on reading the sample: says not to contact the Certifying Authority.
REJECTED = re.compile(r"(?:do not|don.t) (?:directly )?contact the certifying", re.I)
test = [words(json.loads(l)["prompt"]) for f in ("eval_set_hi_en.jsonl", "eval_set.jsonl") for l in (ROOT / "eval" / f).open()]
SOURCES = set((ROOT / "data/rejected_sources.txt").read_text().splitlines())
groups = defaultdict(dict)
for l in open(path):
    r = json.loads(l)
    groups[r["translation_join_id"]][r["target_language_code"]] = r
kept, why, seen = [], Counter(), set()
for g in groups.values():
    if lang not in g or "original" not in g:
        continue
    q, a = g[lang]["original_prompt"].strip(), (g[lang]["original_completion"] or "").strip()
    sq, sa = g["original"]["original_prompt"].strip(), g["original"]["original_completion"].strip()
    if lang == "hi":
        q, a = simple_hindi(q), simple_hindi(a)
    w = words(q)
    failed = [k for k, v in check(a, "check", lang).items() if not v] if a else []
    if not a: r = "no answer"
    elif q == sq or a == sa: r = "not translated"
    elif not language_ok(q, lang): r = "question in the wrong language"
    elif odd_letters(q + a): r = "stray foreign letters"
    elif failed: r = "answer failed " + failed[0]
    elif facts(a) != facts(sa): r = "number or website changed in answer"
    elif REJECTED.search(q + a) or " ".join(sq.split()) in SOURCES: r = "rejected on reading"
    elif "**" in a: r = "answer has markdown"
    elif not 15 <= len(a.split()) <= 220: r = "answer length"
    elif max(len(w & t) / max(1, len(w | t)) for t in test) >= 0.5: r = "close to a test question"
    elif q in seen: r = "duplicate question"
    else:
        seen.add(q); kept.append({"prompt": q, "completion": a}); continue
    why[r] += 1
with open(out, "w") as f:
    f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in kept)
print(lang, "kept", len(kept), "dropped", dict(why))
