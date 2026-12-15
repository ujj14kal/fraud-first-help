"""Filter the adapted rows into the training file. Usage: build_train.py <adapted.jsonl> [more.jsonl ...]"""
import csv, json, random, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from checks import HINDI, check, hinglish

ROLE = re.compile(r"\b(user|assistant|bot)\s*:", re.I)
# Advice that sends a user to a number found on a machine, message or search result.
BAD_SOURCE = re.compile(r"machine (?:par|pe) (?:lage|lagge|likh)\w*[^.\n]{0,20}(?:number|helpline)|google (?:par|pe|se) [^.\n]{0,25}number", re.I)


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


ENGLISH = set("the to of your and is it this for if with immediately report from you or a in that not any".split())


def english_sentence(text):
    """True if a whole sentence is English inside a Hinglish answer."""
    for part in re.split(r"[.!?\n]+", text):
        w = re.findall(r"[a-z]+", part.lower())
        if len(w) >= 6 and not any(x in HINDI - {"to", "me", "the", "na", "par"} for x in w) and sum(x in ENGLISH for x in w) >= 2:
            return True
    return False


# Reviewed and rejected: refuses a legitimate gas delivery code; implies an OTP is told to a shopkeeper;
# invents a code nobody mentioned (bike service, DTDC); wrong word (cable bill); a word in Hindi script (Meesho).
SOURCES = set((ROOT / "data/rejected_sources.txt").read_text().splitlines())
REJECTED = ("gas cylinder delivery wala DAC code maang raha hai", "ration card ka ekyc dukaan pe hua", "bike ki service honda showroom pe",
            "courier bheja dtdc se dukaan jaake", "cable wale ko cash diya 350", "meesho ka parcel wapas lene aaya",
            "Mujhe lagta hai mera digital signature compromise ho gaya hai kyunki mere naam par fake")  # last one: says not to contact the Certifying Authority


# Generated rows that drifted from fraud help into company IT, privacy law, gadgets or trading tips.
OFF_TOPIC = re.compile(r"""\b(ci/cd|pipeline|gdpr|hipaa|ferpa|ndpr|soc 2|nlp|pii|entity recognition|data governance|compliance|civil liberties
|surveillance (?:tech|capitalism)|digital (?:autonomy|anonymity|rights|culture)|machine learning|ai (?:model|system|ethics)|zero-knowledge|e-voting
|layer 2|consortium|self-sovereign|decentralized id|ipfs|tor relay|api keys?|code repository|linux|cloud infrastructure|backend|supply chain
|forensic analysis|software architecture|ad-tech|mobile ecosystem|seo|cookies|fitness tracker|smart ?(?:tv|watch|speaker|home|lock|city)|airpods
|bluetooth|key fob|hard drive|terms of service|vwap|stop-loss|drawdown|risk-reward|risk management|thesis invalid|bear market|meme coin|altcoin
|dogecoin|cheque especial|\bpix\b|mortgage|canon camera|device registration|silicon valley|fortune 500|maritime|forwarding rules|server par)\b""".replace("\n", ""), re.I)
# Dozens of generated rows are the same "my phone is acting strangely" question. Keep only the first few of each kind.
DEVICE = {
    "ransomware": re.compile(r"ransomware|encrypt|files? lock", re.I),
    "strange apps": re.compile(r"spyware|spy app|ajeeb[^.]{0,12} (?:apps?|ads|alerts|sounds|pop-?ups?|files)|unknown app|apne aap (?:open|change|on|install|move)|webcam|camera ki light|battery", re.I),
}
DEVICE_MAX = 25


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


test = [words(json.loads(l)["prompt"]) for l in (ROOT / "eval/eval_set.jsonl").open()]
src = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
rows = [(r.get("enhanced_prompt") or r["prompt"], r.get("enhanced_completion") or "", r.get("expand_row_source") or "seed") for r in src]
rows += [(r["prompt"], r["completion"], "extra") for r in csv.DictReader((ROOT / "data/extra_reviewed.csv").open())]
kept, seen, why, device = [], [], Counter(), Counter()
for p, a, source in rows:
    p, a = p.strip(), a.strip()
    w = words(p)
    failed = [k for k, v in check(a, "check").items() if not v] if a else []
    if not a: r = "no answer"
    elif re.search(r"[\u3040-\u9fff\uac00-\ud7af\u0400-\u04ff]", p + a): r = "stray foreign letters"
    elif p.startswith(REJECTED) or " ".join(p.split()) in SOURCES: r = "rejected on reading"
    elif english_sentence(a): r = "answer has an English sentence"
    elif ROLE.search(p): r = "chat labels in question"
    elif OFF_TOPIC.search(p): r = "off topic"
    elif len(p) < 15: r = "question too short"
    elif not hinglish(p): r = "question not Hinglish"
    elif failed: r = "answer failed " + failed[0]
    elif BAD_SOURCE.search(a): r = "answer trusts an unsafe number source"
    elif "**" in a or "#" in a.replace("##002#", ""): r = "answer has markdown"
    elif not 20 <= len(a.split()) <= 160: r = "answer length"
    elif max(jac(w, t) for t in test) >= 0.5: r = "close to a test question"
    elif any(jac(w, s) >= 0.7 for s in seen): r = "near duplicate question"
    elif (kind := next((k for k, v in DEVICE.items() if v.search(p) and not re.search(r"paise|rupees?|\bbank|otp", p, re.I)), None)) and device[kind] >= DEVICE_MAX: r = "repeated device question"
    else:
        device[kind] += 1
        kept.append({"prompt": p, "completion": a}); seen.append(w); why["kept: " + source] += 1; continue
    why["dropped: " + r] += 1
random.Random(0).shuffle(kept)
with (ROOT / "data/train.jsonl").open("w") as f:
    f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in kept)
n = [len(r["completion"].split()) for r in kept]
print(len(rows), "->", len(kept), "| avg words", sum(n) // len(n), "| over 120:", sum(x > 120 for x in n))
for k, v in sorted(why.items()): print(" ", k, v)
