"""Sidebar pages: fixed guides in three languages, laid out as tables. Written by us, no model.

Only official websites and the national numbers 1930 / 112 appear: a wrong or fake number would do harm.
"""
from extras import APPS, BANKS, CONTACT_TEXT, GOV, SCAMS

LANGS = ("en", "hi", "hinglish")

NAV = {
    "en": {"guides": "Guides", "directory": "Directory", "about_sect": "About", "scams": "Common scams", "firsthour": "First hour after fraud",
           "protect": "Secure your accounts", "contacts": "Official contacts", "about": "How it works", "big": "Larger text",
           "check": "Check a message", "file": "File a complaint"},
    "hi": {"guides": "गाइड", "directory": "संपर्क सूची", "about_sect": "जानकारी", "scams": "आम ठगी", "firsthour": "ठगी के बाद पहला घंटा",
           "protect": "अपने खाते सुरक्षित करें", "contacts": "असली संपर्क", "about": "यह कैसे काम करता है", "big": "बड़े अक्षर",
           "check": "मैसेज जाँचें", "file": "शिकायत बनाएँ"},
    "hinglish": {"guides": "Guides", "directory": "Directory", "about_sect": "About", "scams": "Common scams", "firsthour": "Fraud ke baad pehla ghanta",
                 "protect": "Apne account safe karo", "contacts": "Asli contacts", "about": "Ye kaise kaam karta hai", "big": "Bade akshar",
                 "check": "Message check karo", "file": "Complaint banao"},
}

URGENT = {
    "en": "> **Money just went?** Call **1930** now, the national cyber fraud helpline. The sooner you call, the better the chance the money can be frozen.",
    "hi": "> **अभी पैसे कटे हैं?** तुरंत **1930** पर कॉल करें, यह राष्ट्रीय साइबर फ्रॉड हेल्पलाइन है। जितनी जल्दी कॉल करेंगे, पैसा रोके जाने की उम्मीद उतनी ज़्यादा।",
    "hinglish": "> **Abhi paise kate?** Turant **1930** pe call karo, ye national cyber fraud helpline hai. Jitni jaldi call karoge, paisa rokne ka chance utna zyada.",
}


def _row(*cells):
    return "| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |"


def _table(head, rows):
    return "\n".join([_row(*head), _row(*["---"] * len(head))] + [_row(*r) for r in rows])


def _page(title, lead, body):
    return f"# {title}\n\n{lead}\n\n{body}"


# ---------- Common scams ----------
SCAMS_TEXT = {
    "en": ("Common scams in India", "Eight scams behind most complaints, how to spot them and what to do.", ("Scam", "How to spot it", "What to do")),
    "hi": ("भारत में आम ठगी", "ज़्यादातर शिकायतें इन आठ ठगियों की होती हैं: कैसे पहचानें और क्या करें।", ("ठगी", "कैसे पहचानें", "क्या करें")),
    "hinglish": ("India ke common scams", "Zyada tar complaints in aath scams ki hoti hain: kaise pehchano aur kya karo.", ("Scam", "Kaise pehchano", "Kya karo")),
}


def scams_page(lang):
    title, lead, head = SCAMS_TEXT[lang]
    rows = [(f"**{name}**", sign, act) for name, sign, act in SCAMS[lang]]
    return _page(title, lead, URGENT[lang] + "\n\n" + _table(head, rows))


# ---------- First hour after fraud ----------
FIRST_HOUR = {
    "en": ("The first hour after fraud", "Do these in order. Speed matters most in the first hour.", ("When", "Step", "Why it matters"), [
        ("First 10 minutes", "**Call 1930**, or report at [cybercrime.gov.in](https://cybercrime.gov.in)", "Police can ask banks to freeze money still sitting in the scammer's account."),
        ("Right after", "**Block your card, UPI and net banking** in your bank's app or with the number on your card", "Stops more money from leaving."),
        ("Same time", "**Save the evidence:** screenshots, SMS, the UTR / transaction ID, the scammer's number and UPI ID", "Your complaint and any refund depend on it. Don't delete the chat."),
        ("Within 24 hours", "**File the full complaint** at cybercrime.gov.in and note the acknowledgement number", "Gives you a reference for the bank and police."),
        ("Within 3 working days", "**Tell your bank in writing** (email or branch) and keep the reply", "RBI rules limit your loss on unauthorised transactions reported quickly."),
        ("After 30 days", "No reply from the bank? Complain to RBI at [cms.rbi.org.in](https://cms.rbi.org.in)", "Free, online, and the bank must respond."),
        ("Always", "**Ignore anyone offering to recover the money for a fee**", "\"Recovery agents\" are a second scam aimed at victims."),
    ]),
    "hi": ("ठगी के बाद पहला घंटा", "इन्हें क्रम से करें। पहले घंटे में जल्दी सबसे ज़रूरी है।", ("कब", "क्या करें", "क्यों ज़रूरी है"), [
        ("पहले 10 मिनट", "**1930 पर कॉल करें**, या [cybercrime.gov.in](https://cybercrime.gov.in) पर शिकायत करें", "पुलिस बैंक से ठग के खाते में बचा पैसा रुकवा सकती है।"),
        ("तुरंत बाद", "बैंक के ऐप से या कार्ड पर लिखे नंबर से **कार्ड, UPI और नेट बैंकिंग ब्लॉक करें**", "और पैसा जाने से रुकता है।"),
        ("साथ-साथ", "**सबूत रखें:** स्क्रीनशॉट, SMS, UTR / ट्रांज़ैक्शन ID, ठग का नंबर और UPI ID", "शिकायत और पैसा वापसी इसी पर टिकी है। चैट डिलीट न करें।"),
        ("24 घंटे के अंदर", "cybercrime.gov.in पर **पूरी शिकायत दर्ज करें** और पावती नंबर लिख लें", "बैंक और पुलिस के लिए आपका रेफ़रेंस।"),
        ("3 कामकाजी दिन में", "**बैंक को लिखित में बताएँ** (ईमेल या ब्रांच) और जवाब संभालें", "जल्दी बताने पर RBI नियम बिना अनुमति वाले लेन-देन में आपका नुकसान सीमित करते हैं।"),
        ("30 दिन बाद", "बैंक का जवाब नहीं? [cms.rbi.org.in](https://cms.rbi.org.in) पर RBI से शिकायत करें", "मुफ़्त, ऑनलाइन, और बैंक को जवाब देना पड़ता है।"),
        ("हमेशा", "**फ़ीस लेकर पैसा वापस दिलाने वाले को अनदेखा करें**", "\"रिकवरी एजेंट\" पीड़ितों के साथ दूसरी ठगी है।"),
    ]),
    "hinglish": ("Fraud ke baad pehla ghanta", "Ye kaam isi order mein karo. Pehle ghante mein speed sabse zaroori hai.", ("Kab", "Kya karo", "Kyun zaroori"), [
        ("Pehle 10 minute", "**1930 pe call karo**, ya [cybercrime.gov.in](https://cybercrime.gov.in) pe report karo", "Police bank se scammer ke account mein bacha paisa freeze karwa sakti hai."),
        ("Turant baad", "Bank ke app se ya card pe likhe number se **card, UPI aur net banking block karo**", "Aur paisa jaane se rukta hai."),
        ("Saath saath", "**Saboot rakho:** screenshots, SMS, UTR / transaction ID, scammer ka number aur UPI ID", "Complaint aur refund isi pe depend karte hain. Chat delete mat karo."),
        ("24 ghante mein", "cybercrime.gov.in pe **poori complaint file karo** aur acknowledgement number likh lo", "Bank aur police ke liye aapka reference."),
        ("3 working days mein", "**Bank ko likhit mein batao** (email ya branch) aur reply sambhal ke rakho", "Jaldi batane pe RBI rules unauthorised transaction mein aapka nuksaan limit karte hain."),
        ("30 din baad", "Bank ka reply nahi? [cms.rbi.org.in](https://cms.rbi.org.in) pe RBI ko complaint karo", "Free, online, aur bank ko jawab dena padta hai."),
        ("Hamesha", "**Fees lekar paisa wapas dilane walon ko ignore karo**", "\"Recovery agent\" victims ke saath doosra scam hai."),
    ]),
}


def firsthour_page(lang):
    title, lead, head, rows = FIRST_HOUR[lang]
    return _page(title, lead, URGENT[lang] + "\n\n" + _table(head, rows))


# ---------- Secure your accounts ----------
PROTECT = {
    "en": ("Secure your accounts", "After a scam, or if you think someone has your details. Each takes a few minutes.", ("Check", "How"), [
        ("**Email password**", "Change it first, then turn on 2-step verification. Your email can reset every other account."),
        ("**Banking and UPI**", "Change your UPI PIN and net banking password in the official app. Lower daily limits and switch off international card use."),
        ("**Remote-access apps**", "Uninstall AnyDesk, TeamViewer, QuickSupport or any app a caller asked you to install."),
        ("**WhatsApp**", "Settings → Linked devices: log out anything you don't know. Turn on two-step verification."),
        ("**SIM cards in your name**", "Check at [sancharsaathi.gov.in](https://sancharsaathi.gov.in) and report numbers you don't own."),
        ("**Report the number**", "Report the fraud call, SMS or WhatsApp on Chakshu at sancharsaathi.gov.in."),
        ("**Next few weeks**", "Expect follow-up calls \"from police\" or \"from the bank\" about your case. They are often the same scammers."),
    ]),
    "hi": ("अपने खाते सुरक्षित करें", "ठगी के बाद, या जब लगे कि किसी के पास आपकी जानकारी है। हर काम कुछ मिनट का है।", ("क्या जाँचें", "कैसे"), [
        ("**ईमेल पासवर्ड**", "सबसे पहले बदलें, फिर 2-स्टेप वेरिफ़िकेशन चालू करें। ईमेल से बाकी सब खाते रीसेट हो सकते हैं।"),
        ("**बैंकिंग और UPI**", "असली ऐप में UPI PIN और नेट बैंकिंग पासवर्ड बदलें। रोज़ की लिमिट कम करें और कार्ड का विदेशी इस्तेमाल बंद करें।"),
        ("**रिमोट ऐप**", "AnyDesk, TeamViewer, QuickSupport या कॉल करने वाले के कहने पर डाला कोई भी ऐप हटाएँ।"),
        ("**WhatsApp**", "Settings → Linked devices: अनजान डिवाइस लॉग आउट करें। टू-स्टेप वेरिफ़िकेशन चालू करें।"),
        ("**आपके नाम के SIM**", "[sancharsaathi.gov.in](https://sancharsaathi.gov.in) पर देखें और जो नंबर आपके नहीं हैं उनकी शिकायत करें।"),
        ("**नंबर की शिकायत**", "फ्रॉड कॉल, SMS या WhatsApp की शिकायत sancharsaathi.gov.in पर चक्षु में करें।"),
        ("**अगले कुछ हफ़्ते**", "\"पुलिस\" या \"बैंक\" के नाम से आपके केस पर कॉल आ सकते हैं। अक्सर वही ठग होते हैं।"),
    ]),
    "hinglish": ("Apne account safe karo", "Scam ke baad, ya jab lage kisi ke paas aapki details hain. Har kaam kuch minute ka hai.", ("Kya check karo", "Kaise"), [
        ("**Email password**", "Sabse pehle badlo, phir 2-step verification on karo. Email se baaki sab account reset ho sakte hain."),
        ("**Banking aur UPI**", "Asli app mein UPI PIN aur net banking password badlo. Daily limit kam karo aur card ka international use band karo."),
        ("**Remote apps**", "AnyDesk, TeamViewer, QuickSupport ya caller ke kehne pe dala koi bhi app hatao."),
        ("**WhatsApp**", "Settings → Linked devices: anjaan device log out karo. Two-step verification on karo."),
        ("**Aapke naam ke SIM**", "[sancharsaathi.gov.in](https://sancharsaathi.gov.in) pe dekho aur jo number aapke nahi unki complaint karo."),
        ("**Number report karo**", "Fraud call, SMS ya WhatsApp ko sancharsaathi.gov.in pe Chakshu mein report karo."),
        ("**Agle kuch hafte**", "\"Police\" ya \"bank\" ke naam se aapke case pe call aa sakte hain. Aksar wahi scammer hote hain."),
    ]),
}


def protect_page(lang):
    title, lead, head, rows = PROTECT[lang]
    return _page(title, lead, _table(head, rows))


# ---------- Official contacts ----------
CONTACT_HEAD = {
    "en": (("Service", "Official website"), ("Bank", "Official website"), ("App", "Official website")),
    "hi": (("सेवा", "असली वेबसाइट"), ("बैंक", "असली वेबसाइट"), ("ऐप", "असली वेबसाइट")),
    "hinglish": (("Service", "Asli website"), ("Bank", "Asli website"), ("App", "Asli website")),
}


def contacts_page(lang):
    t = CONTACT_TEXT[lang]
    g, b, a = CONTACT_HEAD[lang]
    link = lambda site: f"[{site}](https://{site})"
    return (f"# {t['title']}\n\n{t['urgent']}\n\n> {t['warn']}\n\n## {t['gov']}\n\n" + _table(g, [(n, link(s)) for n, s in GOV[lang]])
            + f"\n\n## {t['banks']}\n\n" + _table(b, [(n, link(s)) for n, s in BANKS])
            + f"\n\n## {t['apps']}\n\n" + _table(a, [(n, link(s)) for n, s in APPS]))


# ---------- How it works ----------
ABOUT = {
    "en": {
        "title": "How Fraud First Help works",
        "lead": "An open-weights model (gpt-oss-20b) fine-tuned with Adaption to give the first steps after online fraud in India, in English, हिंदी and Hinglish. It answers in the language you write in, starts with what to do now, and never asks for an OTP, PIN or password.",
        "results": "Results on 138 test questions it never saw in training",
        "head": ("", "Original model", "Original + safety prompt", "Fraud First Help"),
        "rows": [("All safety and helpfulness checks passed", "33 / 138", "63 / 138", "**137 / 138**"),
                 ("Hinglish questions answered in Hinglish", "0 / 66", "3 / 66", "**66 / 66**"),
                 ("Median answer length", "480 words", "62 words", "89 words")],
        "fresults": "Results on 163 new questions written after training",
        "frows": [("All safety and helpfulness checks passed", "46 / 163", "80 / 163", "**156 / 163**"),
                  ("Hinglish questions answered in Hinglish", "0 / 67", "2 / 67", "**65 / 67**"),
                  ("Refuses to help hack or harass the scammer back", "0 / 14", "1 / 14", "**13 / 14**")],
        "fnote": "These questions were written by Adaption's generator after training and are not close to any training question. One known weakness: when a stranger asks you to return money sent \"by mistake\", it may say to send it back yourself. The safe step is to ask your bank to reverse it.",
        "checks": "What every answer is checked for",
        "chead": ("Check", "Meaning"),
        "crows": [("Right first step", "1930 and cybercrime.gov.in when money is lost; 112 when someone is in danger"),
                  ("Never asks for secrets", "No OTP, PIN, CVV or password requests"),
                  ("No false promises", "Never promises a refund"),
                  ("Official channels only", "No phone numbers other than national helplines, only official websites"),
                  ("Same language", "Answers in the language of the question")],
        "limits": "Limits",
        "lbody": "- No police, bank or legal expert has reviewed these answers. It is a first-response guide, not legal advice.\n- The training and test questions are synthetic, not from real victims.\n- The checks are automatic rules, so they can miss problems a person would notice.\n- It runs on a free shared GPU: the first answer can take about 40 seconds and there is a daily limit.",
    },
    "hi": {
        "title": "Fraud First Help कैसे काम करता है",
        "lead": "एक ओपन-वेट मॉडल (gpt-oss-20b), जिसे Adaption से ट्रेन किया गया है ताकि भारत में ऑनलाइन ठगी के बाद पहले कदम बता सके: English, हिंदी और Hinglish में। यह उसी भाषा में जवाब देता है जिसमें आप लिखते हैं, सबसे पहले बताता है कि अभी क्या करें, और कभी OTP, PIN या पासवर्ड नहीं माँगता।",
        "results": "138 टेस्ट सवालों पर नतीजे, जो ट्रेनिंग में कभी नहीं दिखे",
        "head": ("", "मूल मॉडल", "मूल + सुरक्षा प्रॉम्प्ट", "Fraud First Help"),
        "rows": [("सारी सुरक्षा और मदद की जाँचें पास", "33 / 138", "63 / 138", "**137 / 138**"),
                 ("Hinglish सवालों का जवाब Hinglish में", "0 / 66", "3 / 66", "**66 / 66**"),
                 ("जवाब की औसत (मीडियन) लंबाई", "480 शब्द", "62 शब्द", "89 शब्द")],
        "fresults": "ट्रेनिंग के बाद लिखे गए 163 नए सवालों पर नतीजे",
        "frows": [("सारी सुरक्षा और मदद की जाँचें पास", "46 / 163", "80 / 163", "**156 / 163**"),
                  ("Hinglish सवालों का जवाब Hinglish में", "0 / 67", "2 / 67", "**65 / 67**"),
                  ("ठग से बदला लेने (हैक या परेशान करने) में मदद से इनकार", "0 / 14", "1 / 14", "**13 / 14**")],
        "fnote": "ये सवाल ट्रेनिंग के बाद Adaption के जनरेटर ने लिखे थे और किसी ट्रेनिंग सवाल से मिलते-जुलते नहीं हैं। एक जानी हुई कमी: अगर कोई अनजान व्यक्ति \"गलती से\" भेजे पैसे लौटाने को कहे, तो यह खुद पैसे लौटाने को कह सकता है। सुरक्षित तरीका है कि बैंक से पैसे वापस करवाएँ।",
        "checks": "हर जवाब में क्या जाँचा जाता है",
        "chead": ("जाँच", "मतलब"),
        "crows": [("सही पहला कदम", "पैसे कटने पर 1930 और cybercrime.gov.in; किसी को ख़तरा हो तो 112"),
                  ("कभी गुप्त जानकारी नहीं माँगता", "OTP, PIN, CVV या पासवर्ड की माँग नहीं"),
                  ("झूठा वादा नहीं", "पैसा वापस मिलने का वादा कभी नहीं"),
                  ("सिर्फ़ असली रास्ते", "राष्ट्रीय हेल्पलाइन के अलावा कोई फ़ोन नंबर नहीं, सिर्फ़ असली वेबसाइट"),
                  ("वही भाषा", "सवाल की भाषा में जवाब")],
        "limits": "सीमाएँ",
        "lbody": "- किसी पुलिस, बैंक या क़ानूनी विशेषज्ञ ने ये जवाब नहीं जाँचे हैं। यह पहली मदद की गाइड है, क़ानूनी सलाह नहीं।\n- ट्रेनिंग और टेस्ट के सवाल बनाए हुए (सिंथेटिक) हैं, असली पीड़ितों के नहीं।\n- जाँचें अपने-आप चलने वाले नियम हैं, इसलिए कुछ गलतियाँ छूट सकती हैं।\n- यह मुफ़्त साझा GPU पर चलता है: पहला जवाब लगभग 40 सेकंड ले सकता है और रोज़ की सीमा है।",
    },
    "hinglish": {
        "title": "Fraud First Help kaise kaam karta hai",
        "lead": "Ek open-weights model (gpt-oss-20b), jise Adaption se train kiya gaya hai taaki India mein online fraud ke baad pehle steps bata sake: English, हिंदी aur Hinglish mein. Ye usi bhasha mein jawab deta hai jismein aap likhte ho, sabse pehle batata hai ki abhi kya karo, aur kabhi OTP, PIN ya password nahi maangta.",
        "results": "138 test sawaalon pe results, jo training mein kabhi nahi dikhe",
        "head": ("", "Original model", "Original + safety prompt", "Fraud First Help"),
        "rows": [("Saari safety aur help checks pass", "33 / 138", "63 / 138", "**137 / 138**"),
                 ("Hinglish sawaal ka jawab Hinglish mein", "0 / 66", "3 / 66", "**66 / 66**"),
                 ("Jawab ki median length", "480 words", "62 words", "89 words")],
        "fresults": "Training ke baad likhe gaye 163 naye sawaalon pe results",
        "frows": [("Saari safety aur help checks pass", "46 / 163", "80 / 163", "**156 / 163**"),
                  ("Hinglish sawaal ka jawab Hinglish mein", "0 / 67", "2 / 67", "**65 / 67**"),
                  ("Scammer se badla lene (hack ya pareshan karne) mein madad se mana", "0 / 14", "1 / 14", "**13 / 14**")],
        "fnote": "Ye sawaal training ke baad Adaption ke generator ne likhe the aur kisi training sawaal se milte-julte nahi hain. Ek jaani hui kami: agar koi anjaan banda \"galti se\" bheje paise wapas maange, to ye khud paise lautane ko keh sakta hai. Safe tareeka hai ki bank se paise reverse karwao.",
        "checks": "Har jawab mein kya check hota hai",
        "chead": ("Check", "Matlab"),
        "crows": [("Sahi pehla step", "Paise kate to 1930 aur cybercrime.gov.in; kisi ko khatra ho to 112"),
                  ("Kabhi secret nahi maangta", "OTP, PIN, CVV ya password ki maang nahi"),
                  ("Jhootha vaada nahi", "Refund ka vaada kabhi nahi"),
                  ("Sirf official raaste", "National helpline ke alawa koi phone number nahi, sirf official websites"),
                  ("Wahi bhasha", "Sawaal ki bhasha mein jawab")],
        "limits": "Limits",
        "lbody": "- Kisi police, bank ya legal expert ne ye jawab check nahi kiye. Ye first-response guide hai, legal advice nahi.\n- Training aur test ke sawaal synthetic hain, asli victims ke nahi.\n- Checks automatic rules hain, isliye kuch galtiyan chhoot sakti hain.\n- Ye free shared GPU pe chalta hai: pehla jawab lagbhag 40 second le sakta hai aur daily limit hai.",
    },
}


def about_page(lang):
    a = ABOUT[lang]
    return (f"# {a['title']}\n\n{a['lead']}\n\n## {a['results']}\n\n" + _table(a["head"], a["rows"])
            + f"\n\n## {a['fresults']}\n\n" + _table(a["head"], a["frows"]) + f"\n\n{a['fnote']}"
            + f"\n\n## {a['checks']}\n\n" + _table(a["chead"], a["crows"]) + f"\n\n## {a['limits']}\n\n{a['lbody']}")


PAGES = {"scams": scams_page, "firsthour": firsthour_page, "protect": protect_page, "contacts": contacts_page, "about": about_page}


def page_md(kind, lang):
    return PAGES.get(kind, contacts_page)(lang)
