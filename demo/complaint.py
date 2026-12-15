"""Complaint helper and WhatsApp share: fixed templates, no model, so nothing here can be made up by the AI."""
import re
from urllib.parse import quote

KINDS = ["upi", "call", "job", "invest", "loan", "shop", "sextortion", "other"]
METHODS = ["upi", "card", "bank", "wallet", "other"]

UI = {
    "en": {
        "file": "Help me file the complaint", "share": "Share on WhatsApp", "back": "← Back to chat",
        "direct": "Already lost money? Make your complaint now →", "speak": "Speak",
        "title": "Make your complaint",
        "intro": "Fill in what you know and leave the rest empty. You get complaint text to paste at cybercrime.gov.in "
                 "and what to say when you call 1930.",
        "privacy": "Nothing here is saved. Never type an OTP, PIN, CVV, password or full card number.",
        "kind": "What kind of fraud?", "amount": "Amount lost (₹)", "when": "Date and time",
        "method": "Paid through", "txn": "Transaction ID / UTR", "scammer": "Scammer's phone, UPI ID, website or account",
        "story": "What happened, in your words",
        "when_ph": "e.g. 14 Dec, 7:30 pm", "txn_ph": "From your bank SMS or UPI app", "amount_ph": "e.g. 12000",
        "scammer_ph": "e.g. +91 98xxxxxx10, fraud@upi",
        "make": "Make my complaint", "out": "Complaint text: copy and paste it at cybercrime.gov.in",
        "kinds": ["UPI / OTP / bank fraud", "Fake police or officer call (digital arrest)", "Online job / task scam",
                  "Investment / trading scam", "Loan app fraud or harassment", "Online shopping / fake seller",
                  "Sextortion / blackmail", "Other"],
        "methods": ["UPI", "Debit or credit card", "Net banking / bank transfer", "Wallet", "Other"],
        "mic_none": "Voice typing doesn't work in this browser. Try Chrome or Edge.",
        "mic_denied": "Allow the microphone to speak your question.",
    },
    "hi": {
        "file": "शिकायत दर्ज करने में मदद", "share": "WhatsApp पर भेजें", "back": "← बातचीत पर वापस",
        "direct": "पैसे कट गए हैं? अभी अपनी शिकायत बनाइए →", "speak": "बोलकर लिखें",
        "title": "अपनी शिकायत बनाइए",
        "intro": "जो पता है वह भरिए, बाकी खाली छोड़ दीजिए। आपको cybercrime.gov.in पर डालने के लिए शिकायत का टेक्स्ट "
                 "और 1930 पर कॉल करते समय क्या बोलना है, दोनों मिलेंगे।",
        "privacy": "यहाँ कुछ भी सेव नहीं होता। OTP, PIN, CVV, पासवर्ड या पूरा कार्ड नंबर कभी न लिखें।",
        "kind": "किस तरह की ठगी?", "amount": "कितने पैसे गए (₹)", "when": "तारीख़ और समय",
        "method": "पैसे कैसे गए", "txn": "ट्रांज़ैक्शन ID / UTR", "scammer": "ठग का फ़ोन, UPI ID, वेबसाइट या खाता",
        "story": "क्या हुआ, अपने शब्दों में",
        "when_ph": "जैसे 14 दिसंबर, शाम 7:30", "txn_ph": "बैंक के SMS या UPI ऐप से", "amount_ph": "जैसे 12000",
        "scammer_ph": "जैसे +91 98xxxxxx10, fraud@upi",
        "make": "मेरी शिकायत बनाइए", "out": "शिकायत का टेक्स्ट: कॉपी करके cybercrime.gov.in पर डालें",
        "kinds": ["UPI / OTP / बैंक फ्रॉड", "नकली पुलिस या अफ़सर का कॉल (डिजिटल अरेस्ट)", "ऑनलाइन नौकरी / टास्क स्कैम",
                  "निवेश / ट्रेडिंग स्कैम", "लोन ऐप फ्रॉड या परेशान करना", "ऑनलाइन शॉपिंग / नकली विक्रेता",
                  "सेक्सटॉर्शन / ब्लैकमेल", "अन्य"],
        "methods": ["UPI", "डेबिट या क्रेडिट कार्ड", "नेट बैंकिंग / बैंक ट्रांसफ़र", "वॉलेट", "अन्य"],
        "mic_none": "इस ब्राउज़र में बोलकर लिखना काम नहीं करता। Chrome या Edge आज़माएँ।",
        "mic_denied": "बोलकर लिखने के लिए माइक्रोफ़ोन की अनुमति दें।",
    },
    "hinglish": {
        "file": "Complaint file karne mein madad", "share": "WhatsApp pe bhejo", "back": "← Chat pe wapas",
        "direct": "Paise kat gaye? Abhi apni complaint banao →", "speak": "Bolkar likho",
        "title": "Apni complaint banao",
        "intro": "Jo pata hai wo bharo, baaki khaali chhod do. Aapko cybercrime.gov.in pe paste karne ke liye complaint "
                 "(English mein) aur 1930 pe call karte waqt kya bolna hai, dono milenge.",
        "privacy": "Yahan kuch bhi save nahi hota. OTP, PIN, CVV, password ya poora card number kabhi mat likho.",
        "kind": "Kis tarah ka fraud?", "amount": "Kitne paise gaye (₹)", "when": "Date aur time",
        "method": "Paise kaise gaye", "txn": "Transaction ID / UTR", "scammer": "Scammer ka phone, UPI ID, website ya account",
        "story": "Kya hua, apne shabdon mein",
        "when_ph": "jaise 14 Dec, shaam 7:30", "txn_ph": "Bank SMS ya UPI app se", "amount_ph": "jaise 12000",
        "scammer_ph": "jaise +91 98xxxxxx10, fraud@upi",
        "make": "Meri complaint banao", "out": "Complaint ka text: copy karke cybercrime.gov.in pe paste karo",
        "kinds": ["UPI / OTP / bank fraud", "Nakli police ya officer ka call (digital arrest)", "Online job / task scam",
                  "Investment / trading scam", "Loan app fraud ya harassment", "Online shopping / nakli seller",
                  "Sextortion / blackmail", "Other"],
        "methods": ["UPI", "Debit ya credit card", "Net banking / bank transfer", "Wallet", "Other"],
        "mic_none": "Is browser mein bolkar likhna kaam nahi karta. Chrome ya Edge try karo.",
        "mic_denied": "Bolkar likhne ke liye microphone allow karo.",
    },
}

# The complaint itself goes to an official portal, so Hinglish users get it in English.
DOC_LANG = {"en": "en", "hi": "hi", "hinglish": "en"}

DOC = {
    "en": {
        "blank": "[fill in]",
        "head": "To: National Cyber Crime Reporting Portal (cybercrime.gov.in)\nSubject: Complaint of online fraud – {kind}\n\n"
                "I want to report an online fraud.\n\n",
        "story": "What happened: {v}", "kind": "Type of fraud: {v}", "when": "Date and time: {v}",
        "amount": "Amount lost: {v}", "method": "Paid through: {v}", "txn": "Transaction ID / UTR: {v}",
        "scammer": "Scammer's phone / UPI ID / website / account: {v}",
        "ask_money": "I request that these transactions be traced, that the money be put on hold in the receiving "
                     "account(s), and that action be taken against the people responsible.",
        "ask": "I request that this be investigated and that action be taken against the people responsible.",
        "proof": "I can share screenshots, SMS and call records as evidence.",
        "sign": "Name: [your name]\nPhone: [your phone number]",
        "sign_money": "Name: [your name]\nPhone: [your phone number]\nBank and account (last 4 digits only): [fill in]",
    },
    "hi": {
        "blank": "[भरें]",
        "head": "सेवा में: राष्ट्रीय साइबर अपराध रिपोर्टिंग पोर्टल (cybercrime.gov.in)\nविषय: ऑनलाइन धोखाधड़ी की शिकायत – {kind}\n\n"
                "मैं एक ऑनलाइन धोखाधड़ी की शिकायत दर्ज करना चाहता/चाहती हूँ।\n\n",
        "story": "क्या हुआ: {v}", "kind": "धोखाधड़ी का प्रकार: {v}", "when": "तारीख़ और समय: {v}",
        "amount": "गई हुई रकम: {v}", "method": "भुगतान का तरीका: {v}", "txn": "ट्रांज़ैक्शन ID / UTR: {v}",
        "scammer": "ठग का फ़ोन नंबर / UPI ID / वेबसाइट / खाता: {v}",
        "ask_money": "मेरा अनुरोध है कि इन लेन-देन की जाँच की जाए, जिन खातों में पैसा गया है उनमें रकम रोकी जाए, "
                     "और ज़िम्मेदार लोगों पर कार्रवाई की जाए।",
        "ask": "मेरा अनुरोध है कि इसकी जाँच की जाए और ज़िम्मेदार लोगों पर कार्रवाई की जाए।",
        "proof": "सबूत के तौर पर मैं स्क्रीनशॉट, SMS और कॉल रिकॉर्ड दे सकता/सकती हूँ।",
        "sign": "नाम: [अपना नाम]\nफ़ोन: [अपना नंबर]",
        "sign_money": "नाम: [अपना नाम]\nफ़ोन: [अपना नंबर]\nबैंक और खाता (सिर्फ़ आख़िरी 4 अंक): [भरें]",
    },
}

SCRIPT = {
    "en": "Hello, I want to report an online financial fraud. On {when}, {amount} was taken from my account through "
          "{method}. The transaction ID / UTR is {txn}. The money went to {scammer}. Please register my complaint "
          "and help stop the money.",
    "hi": "नमस्ते, मुझे एक ऑनलाइन धोखाधड़ी की शिकायत करनी है। {when} को मेरे खाते से {amount} {method} के ज़रिए कट गए। "
          "ट्रांज़ैक्शन ID / UTR है {txn}। पैसा {scammer} पर गया। कृपया मेरी शिकायत दर्ज करें और पैसा रोकने में मदद करें।",
    "hinglish": "Namaste, mujhe ek online financial fraud report karna hai. {when} ko mere account se {amount} "
                "{method} ke through kat gaye. Transaction ID / UTR hai {txn}. Paisa {scammer} pe gaya. "
                "Please meri complaint register kijiye aur paisa rokne mein madad kijiye.",
}
SCRIPT_BLANK = {"en": "[fill in]", "hi": "[भरें]", "hinglish": "[bharo]"}

STEPS = {
    "en": {
        "call_title": "**What to say when you call 1930**",
        "money": "**Do these now, in this order**\n\n"
                 "1. **Call 1930.** The sooner you report, the better the chance the money can still be stopped.\n"
                 "2. **Call your bank** on the number in its official app or on the back of your card. Ask them to block "
                 "your card or UPI and to raise a fraud dispute.\n"
                 "3. **File the complaint at cybercrime.gov.in** and paste the text above. Fill in your name and number.\n"
                 "4. **Keep the proof:** screenshots, SMS, call log, bank statement. Don't delete the chat with the scammer.\n"
                 "5. **Write down the complaint number** you get from 1930 and from the portal.",
        "no_money": "**Next steps**\n\n"
                    "1. **File the complaint at cybercrime.gov.in** and paste the text above. Fill in your name and number.\n"
                    "2. **Keep the proof:** screenshots, messages, call log. Don't delete the chat with the scammer.\n"
                    "3. **Don't pay anything** and stop replying to the scammer.\n"
                    "4. **If money is lost later, call 1930 at once. If you are in danger, call 112.**",
        "card": "⚠️ It looks like you typed a full card number. We replaced it with the last 4 digits. "
                "Never share full card numbers with anyone.",
    },
    "hi": {
        "call_title": "**1930 पर कॉल करते समय क्या बोलें**",
        "money": "**ये अभी करें, इसी क्रम में**\n\n"
                 "1. **1930 पर कॉल करें।** जितनी जल्दी शिकायत करेंगे, पैसा रुकने की संभावना उतनी ज़्यादा होगी।\n"
                 "2. **अपने बैंक को कॉल करें**, उसके आधिकारिक ऐप में या कार्ड के पीछे लिखे नंबर पर। कार्ड या UPI ब्लॉक करवाएँ "
                 "और फ्रॉड की शिकायत (डिस्प्यूट) दर्ज करवाएँ।\n"
                 "3. **cybercrime.gov.in पर शिकायत दर्ज करें** और ऊपर का टेक्स्ट पेस्ट करें। अपना नाम और नंबर भरें।\n"
                 "4. **सबूत संभालकर रखें:** स्क्रीनशॉट, SMS, कॉल लॉग, बैंक स्टेटमेंट। ठग से हुई बातचीत डिलीट न करें।\n"
                 "5. **शिकायत नंबर लिख लें** जो 1930 और पोर्टल से मिले।",
        "no_money": "**आगे क्या करें**\n\n"
                    "1. **cybercrime.gov.in पर शिकायत दर्ज करें** और ऊपर का टेक्स्ट पेस्ट करें। अपना नाम और नंबर भरें।\n"
                    "2. **सबूत संभालकर रखें:** स्क्रीनशॉट, मैसेज, कॉल लॉग। ठग से हुई बातचीत डिलीट न करें।\n"
                    "3. **कोई पैसा न दें** और ठग को जवाब देना बंद करें।\n"
                    "4. **अगर बाद में पैसे कटें तो तुरंत 1930 पर कॉल करें। ख़तरे में हों तो 112 पर।**",
        "card": "⚠️ लगता है आपने पूरा कार्ड नंबर लिखा है। हमने उसे आख़िरी 4 अंकों से बदल दिया है। "
                "पूरा कार्ड नंबर कभी किसी को न दें।",
    },
    "hinglish": {
        "call_title": "**1930 pe call karte waqt kya bolna hai**",
        "money": "**Ye abhi karo, isi order mein**\n\n"
                 "1. **1930 pe call karo.** Jitni jaldi report karoge, paisa rukne ka chance utna zyada hai.\n"
                 "2. **Apne bank ko call karo**, uske official app mein ya card ke peeche likhe number pe. Card ya UPI "
                 "block karwao aur fraud dispute raise karwao.\n"
                 "3. **cybercrime.gov.in pe complaint file karo** aur upar wala text paste karo. Apna naam aur number bharo.\n"
                 "4. **Proof sambhaal ke rakho:** screenshots, SMS, call log, bank statement. Scammer wali chat delete mat karo.\n"
                 "5. **Complaint number likh lo** jo 1930 aur portal se mile.",
        "no_money": "**Aage kya karna hai**\n\n"
                    "1. **cybercrime.gov.in pe complaint file karo** aur upar wala text paste karo. Apna naam aur number bharo.\n"
                    "2. **Proof sambhaal ke rakho:** screenshots, messages, call log. Scammer wali chat delete mat karo.\n"
                    "3. **Koi paisa mat do** aur scammer ko reply karna band karo.\n"
                    "4. **Agar baad mein paise katen to turant 1930 pe call karo. Khatre mein ho to 112 pe.**",
        "card": "⚠️ Lagta hai aapne poora card number likha hai. Humne use last 4 digits se badal diya hai. "
                "Poora card number kabhi kisi ko mat do.",
    },
}

SHARE_FOOTER = {
    "en": "— Shared from Fraud First Help (an AI demo; it can make mistakes). Cyber fraud helpline: 1930",
    "hi": "— Fraud First Help से भेजा गया (AI डेमो; इससे ग़लती हो सकती है)। साइबर फ्रॉड हेल्पलाइन: 1930",
    "hinglish": "— Fraud First Help se bheja gaya (AI demo; galti ho sakti hai). Cyber fraud helpline: 1930",
}

CARD = re.compile(r"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)")
MAX_STORY = 1500
MAX_SHARE = 1200


def kind_choices(lang):
    return list(zip(UI[lang]["kinds"], KINDS))


def method_choices(lang):
    return list(zip(UI[lang]["methods"], METHODS))


def _luhn(digits):
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def mask_cards(text):
    """Replace anything that looks like a full card number with its last 4 digits. Returns (text, found)."""
    found = False

    def repl(m):
        nonlocal found
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and _luhn(digits):
            found = True
            return "XXXX XXXX XXXX " + digits[-4:]
        return m.group()

    return CARD.sub(repl, text or ""), found


def rupees(text):
    """'12000' -> '₹12,000' (Indian grouping). Anything that isn't a plain number is kept as typed."""
    raw = (text or "").strip()
    num = re.sub(r"[₹,\s]|rs\.?|inr", "", raw, flags=re.I)
    if not re.fullmatch(r"\d+(\.\d{1,2})?", num):
        return raw
    whole, _, paise = num.partition(".")
    whole = whole.lstrip("0") or "0"
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return "₹" + ",".join(groups + [tail]) + ("." + paise if paise else "")


def _label(choices, value, default=""):
    return dict((v, k) for k, v in choices).get(value, default)


def make_complaint(lang, kind, amount, when, method, txn, scammer, story):
    """Returns (warning, complaint_text, steps_markdown). Fields left empty become placeholders."""
    doc_lang = DOC_LANG[lang]
    d = DOC[doc_lang]
    clean = {}
    warned = False
    for key, value in (("amount", amount), ("when", when), ("scammer", scammer), ("story", story)):
        value, found = mask_cards((value or "").strip())
        warned |= found
        clean[key] = value
    clean["story"] = clean["story"][:MAX_STORY]
    clean["amount"] = rupees(clean["amount"])
    clean["txn"] = (txn or "").strip()
    money = bool(clean["amount"] or clean["txn"])

    kind_doc = _label(kind_choices(doc_lang), kind, _label(kind_choices(doc_lang), "other"))
    method_doc = _label(method_choices(doc_lang), method)
    fill = lambda v: v or d["blank"]

    lines = [d["story"].format(v=fill(clean["story"])), d["kind"].format(v=kind_doc), d["when"].format(v=fill(clean["when"]))]
    if money:
        lines += [d["amount"].format(v=fill(clean["amount"])), d["method"].format(v=fill(method_doc)),
                  d["txn"].format(v=fill(clean["txn"]))]
    lines.append(d["scammer"].format(v=fill(clean["scammer"])))
    text = (d["head"].format(kind=kind_doc) + "\n".join(lines) + "\n\n" + (d["ask_money"] if money else d["ask"])
            + " " + d["proof"] + "\n\n" + (d["sign_money"] if money else d["sign"]))

    s = STEPS[lang]
    if money:
        blank = SCRIPT_BLANK[lang]
        script = SCRIPT[lang].format(when=clean["when"] or blank, amount=clean["amount"] or blank,
                                     method=_label(method_choices(lang), method) or blank,
                                     txn=clean["txn"] or blank, scammer=clean["scammer"] or blank)
        steps = f"{s['call_title']}\n\n> {script}\n\n{s['money']}"
    else:
        steps = s["no_money"]
    return (s["card"] if warned else ""), text, steps


def first_user_message(history):
    for m in history or []:
        if m.get("role") == "user":
            c = m.get("content")
            return c if isinstance(c, str) else "".join(p.get("text", "") for p in c if isinstance(p, dict))
    return ""


def whatsapp_link(answer, lang, separator="\n\n---\n\n"):
    """A wa.me link carrying only the answer (never the person's own question), without markdown."""
    text = (answer or "").split(separator)[-1]  # drop the page's crisis text, if any
    text = re.sub(r"\*\*|__|`|^#+\s*", "", text, flags=re.M).strip()
    if len(text) > MAX_SHARE:
        text = text[:MAX_SHARE].rsplit(" ", 1)[0] + "…"
    return "https://wa.me/?text=" + quote(text + "\n\n" + SHARE_FOOTER[lang])
