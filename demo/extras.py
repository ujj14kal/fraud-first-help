"""Page extras: read aloud, official contacts, complaint download, "check a message". Fixed text, no model."""
import os, re, tempfile

X = {
    "en": {
        "listen": "Listen", "stop": "Stop", "contacts": "Official bank & app contacts", "close": "← Back",
        "check": "Check a suspicious message", "check_prefix": "Is this message a scam? Here it is: ",
        "check_ph": "Paste the SMS, WhatsApp message or call details here…",
        "download": "Download complaint", "nav_check": "Check a message", "nav_file": "File a complaint", "nav_contacts": "Official contacts", "nav_scams": "Common scams", "nav_big": "Larger text", "nav_tools": "Tools", "nav_help": "Urgent help", "scams": "Know the common scams", "big": "Larger text", "voice_none": "Reading aloud doesn't work in this browser.",
    },
    "hi": {
        "listen": "सुनें", "stop": "रोकें", "contacts": "बैंक और ऐप के असली संपर्क", "close": "← वापस",
        "check": "संदिग्ध मैसेज जाँचें", "check_prefix": "क्या यह मैसेज फ्रॉड है? मैसेज यह है: ",
        "check_ph": "SMS, WhatsApp मैसेज या कॉल की बात यहाँ पेस्ट करें…",
        "download": "शिकायत डाउनलोड करें", "nav_check": "मैसेज जाँचें", "nav_file": "शिकायत बनाएँ", "nav_contacts": "असली संपर्क", "nav_scams": "आम ठगी", "nav_big": "बड़े अक्षर", "nav_tools": "टूल", "nav_help": "तुरंत मदद", "scams": "आम ठगी पहचानें", "big": "बड़े अक्षर", "voice_none": "इस ब्राउज़र में पढ़कर सुनाना काम नहीं करता।",
    },
    "hinglish": {
        "listen": "Suno", "stop": "Roko", "contacts": "Bank aur app ke asli contact", "close": "← Wapas",
        "check": "Shaky message check karo", "check_prefix": "Ye message scam hai kya? Message ye hai: ",
        "check_ph": "SMS, WhatsApp message ya call ki baat yahan paste karo…",
        "download": "Complaint download karo", "nav_check": "Message check karo", "nav_file": "Complaint banao", "nav_contacts": "Asli contacts", "nav_scams": "Common scams", "nav_big": "Bade akshar", "nav_tools": "Tools", "nav_help": "Turant madad", "scams": "Common scams pehchano", "big": "Bade akshar", "voice_none": "Is browser mein padhkar sunana kaam nahi karta.",
    },
}

# Official websites only, no phone numbers: a wrong number would do harm, and fake helpline numbers are a scam in themselves.
BANKS = [("SBI", "sbi.co.in"), ("HDFC Bank", "hdfcbank.com"), ("ICICI Bank", "icicibank.com"), ("Axis Bank", "axisbank.com"),
         ("Kotak Mahindra Bank", "kotak.com"), ("Punjab National Bank", "pnbindia.in"), ("Bank of Baroda", "bankofbaroda.in"),
         ("Canara Bank", "canarabank.com"), ("Union Bank of India", "unionbankofindia.co.in"), ("IDFC FIRST Bank", "idfcfirstbank.com"),
         ("Yes Bank", "yesbank.in"), ("IndusInd Bank", "indusind.com")]
APPS = [("PhonePe", "phonepe.com"), ("Google Pay", "support.google.com/pay/india"), ("Paytm", "paytm.com"),
        ("BHIM (NPCI)", "bhimupi.org.in"), ("Amazon Pay", "amazon.in")]
GOV = {
    "en": [("Report cyber fraud", "cybercrime.gov.in"), ("Report fraud calls/SMS (Chakshu), block a lost phone", "sancharsaathi.gov.in"),
           ("Complain about a bank to RBI", "cms.rbi.org.in"), ("Check if a company may take deposits (RBI Sachet)", "sachet.rbi.org.in")],
    "hi": [("साइबर फ्रॉड की शिकायत", "cybercrime.gov.in"), ("फ्रॉड कॉल/SMS की शिकायत (चक्षु), खोया फ़ोन ब्लॉक करें", "sancharsaathi.gov.in"),
           ("बैंक की शिकायत RBI से", "cms.rbi.org.in"), ("कंपनी जमा ले सकती है या नहीं (RBI सचेत)", "sachet.rbi.org.in")],
    "hinglish": [("Cyber fraud ki complaint", "cybercrime.gov.in"), ("Fraud call/SMS report (Chakshu), khoya phone block", "sancharsaathi.gov.in"),
                 ("Bank ki shikayat RBI se", "cms.rbi.org.in"), ("Company deposit le sakti hai ya nahi (RBI Sachet)", "sachet.rbi.org.in")],
}
CONTACT_TEXT = {
    "en": {"title": "Official contacts", "warn": "**Never call a helpline number from a Google search, an ad, a social media "
           "comment or a message.** Fake customer care numbers are one of the most common scams. Use the number on the back of your "
           "card, in your passbook, or inside the bank's own app, or open the official website below.",
           "banks": "Banks", "apps": "UPI apps", "gov": "Government", "urgent": "Money just went? Call **1930** first."},
    "hi": {"title": "असली संपर्क", "warn": "**Google सर्च, विज्ञापन, सोशल मीडिया कमेंट या किसी मैसेज में मिला हेल्पलाइन नंबर कभी न "
           "मिलाएँ।** नकली कस्टमर केयर नंबर सबसे आम ठगी में से एक है। कार्ड के पीछे, पासबुक में या बैंक के अपने ऐप में लिखा नंबर "
           "इस्तेमाल करें, या नीचे दी गई असली वेबसाइट खोलें।",
           "banks": "बैंक", "apps": "UPI ऐप", "gov": "सरकारी", "urgent": "अभी पैसे कटे हैं? पहले **1930** पर कॉल करें।"},
    "hinglish": {"title": "Asli contacts", "warn": "**Google search, ad, social media comment ya kisi message mein mila helpline "
                 "number kabhi mat milao.** Fake customer care number sabse common scam hai. Card ke peeche, passbook mein ya bank "
                 "ke apne app mein likha number use karo, ya neeche di gayi asli website kholo.",
                 "banks": "Bank", "apps": "UPI apps", "gov": "Sarkari", "urgent": "Abhi paise kate? Pehle **1930** pe call karo."},
}


def _links(items):
    return " · ".join(f"[{name}](https://{site})" for name, site in items)


def contacts_md(lang):
    t = CONTACT_TEXT[lang]
    gov = "\n".join(f"- {name}: [{site}](https://{site})" for name, site in GOV[lang])
    return (f"## {t['title']}\n\n{t['urgent']}\n\n{t['warn']}\n\n**{t['gov']}**\n{gov}\n\n"
            f"**{t['banks']}:** {_links(BANKS)}\n\n**{t['apps']}:** {_links(APPS)}")


def plain_steps(md):
    """Markdown steps to plain text for the downloaded file."""
    md = re.sub(r"^>\s?", "", md, flags=re.M)
    md = re.sub(r"\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`", lambda m: next(g for g in m.groups() if g), md)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r"\1 (\2)", md).strip()


def complaint_file(text, steps):
    """Write the complaint and the call steps to a new temporary file (unique per request) and return its path."""
    d = tempfile.mkdtemp(prefix="ffh_")
    path = os.path.join(d, "cyber-complaint.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write((text or "").strip() + "\n\n" + "-" * 40 + "\n\n" + plain_steps(steps or "") + "\n")
    return path


def check_prefill(current, lang):
    """Start the message box with "is this a scam?" in the page language, keeping anything already typed."""
    p = X[lang]["check_prefix"]
    cur = (current or "").strip()
    if any(cur.startswith(v["check_prefix"].strip()) for v in X.values()):
        return current
    return p + cur


# ---------- common scams: fixed cards, written by us, short enough to read in a minute ----------
SCAM_TITLE = {"en": "Know the common scams", "hi": "आम ठगी पहचानें", "hinglish": "Common scams pehchano"}
SCAMS = {
    "en": [
        ("Fake police / CBI video call (\"digital arrest\")", "Police, CBI, ED or customs never arrest or question anyone on a video call, and never ask for money to \"clear your name\". There is no such thing as a digital arrest.", "Cut the call. Don't pay. If you feel threatened, call 112."),
        ("OTP, UPI PIN or QR code", "You need a UPI PIN or a QR scan only to **send** money, never to receive it. No bank, app or company ever asks for your OTP.", "Never share an OTP, PIN or CVV. Decline collect requests you didn't expect."),
        ("KYC, SIM or electricity \"will be blocked tonight\"", "Real companies don't threaten you by SMS from a personal number with a link or a number to call.", "Don't click or call. Check in the official app or at the office."),
        ("Part-time job / Telegram tasks", "Small payments for likes or reviews at first, then you must \"deposit\" to unlock earnings or reach a \"VIP level\".", "A real job never asks you to pay. Stop paying; the money will not come back by paying more."),
        ("Fake customer care", "Numbers found on Google, social media or ads that ask you to install AnyDesk, TeamViewer or another app, or to share your screen.", "Use only the number on your card, passbook or the official app. Never install an app a caller asks for."),
        ("Voice clone / family emergency", "A call in a relative's voice asking for money urgently for an accident, hospital or police. AI can copy a voice from a short clip.", "Hang up and call the person back on the number you already have. Agree a family code word."),
        ("Investment, trading and crypto groups", "WhatsApp or Telegram groups, or a friend met online, promising sure or daily profits. The app shows big gains but you can't withdraw.", "Don't invest through links from strangers. Fees to \"withdraw\" are part of the scam."),
        ("Loan app threats, blackmail and \"recovery agents\"", "Morphed photos sent to your contacts, or someone offering to recover lost money for a fee.", "Don't pay: it never stops. Keep screenshots and report at cybercrime.gov.in. Anyone asking a fee to recover money is a scammer too."),
    ],
    "hi": [
        ("नकली पुलिस / CBI वीडियो कॉल (\"डिजिटल अरेस्ट\")", "पुलिस, CBI, ED या कस्टम कभी वीडियो कॉल पर गिरफ़्तार या पूछताछ नहीं करते, और \"नाम साफ़ करने\" के लिए पैसे नहीं माँगते। डिजिटल अरेस्ट जैसी कोई चीज़ नहीं होती।", "कॉल काटें। पैसे न दें। डर लगे तो 112 पर कॉल करें।"),
        ("OTP, UPI PIN या QR कोड", "UPI PIN या QR स्कैन सिर्फ़ पैसे **भेजने** के लिए होता है, पाने के लिए कभी नहीं। कोई बैंक, ऐप या कंपनी OTP नहीं माँगती।", "OTP, PIN या CVV कभी न बताएँ। अनजानी पेमेंट रिक्वेस्ट मंज़ूर न करें।"),
        ("KYC, SIM या बिजली \"आज रात बंद हो जाएगी\"", "असली कंपनियाँ किसी निजी नंबर से लिंक या कॉल करने का नंबर भेजकर धमकी नहीं देतीं।", "लिंक न खोलें, नंबर न मिलाएँ। असली ऐप या दफ़्तर से पता करें।"),
        ("पार्ट-टाइम जॉब / टेलीग्राम टास्क", "पहले लाइक या रिव्यू के छोटे पैसे मिलते हैं, फिर कमाई निकालने या \"VIP लेवल\" के लिए पैसे जमा करने को कहा जाता है।", "असली नौकरी कभी पैसे नहीं माँगती। पैसे देना बंद करें, और पैसे देने से पुराने पैसे वापस नहीं आएँगे।"),
        ("नकली कस्टमर केयर", "Google, सोशल मीडिया या विज्ञापन में मिले नंबर, जो AnyDesk, TeamViewer जैसा ऐप डलवाते हैं या स्क्रीन शेयर करवाते हैं।", "सिर्फ़ कार्ड, पासबुक या असली ऐप में लिखा नंबर इस्तेमाल करें। कॉल करने वाले के कहने पर कोई ऐप न डालें।"),
        ("आवाज़ की नकल / घर वालों की इमरजेंसी", "किसी रिश्तेदार की आवाज़ में एक्सीडेंट, अस्पताल या पुलिस के नाम पर तुरंत पैसे की माँग। AI छोटी सी रिकॉर्डिंग से आवाज़ नकल कर सकता है।", "फ़ोन काटें और उस व्यक्ति को उसके पुराने नंबर पर ख़ुद कॉल करें। परिवार में एक कोड शब्द तय करें।"),
        ("निवेश, ट्रेडिंग और क्रिप्टो ग्रुप", "WhatsApp या टेलीग्राम ग्रुप, या ऑनलाइन मिला कोई दोस्त, पक्के या रोज़ के मुनाफ़े का वादा करता है। ऐप में मुनाफ़ा दिखता है पर पैसा निकलता नहीं।", "अनजान लोगों के लिंक से निवेश न करें। पैसा \"निकालने\" की फ़ीस भी ठगी का हिस्सा है।"),
        ("लोन ऐप की धमकी, ब्लैकमेल और \"रिकवरी एजेंट\"", "आपकी बदली हुई (मॉर्फ़्ड) फ़ोटो आपके संपर्कों को भेजना, या फ़ीस लेकर खोया पैसा वापस दिलाने का दावा।", "पैसे न दें, यह कभी रुकता नहीं। स्क्रीनशॉट रखें और cybercrime.gov.in पर शिकायत करें। पैसा वापस दिलाने के लिए फ़ीस माँगने वाला भी ठग है।"),
    ],
    "hinglish": [
        ("Nakli police / CBI video call (\"digital arrest\")", "Police, CBI, ED ya customs kabhi video call pe arrest ya poochtaach nahi karte, aur \"naam clear karne\" ke liye paise nahi maangte. Digital arrest jaisa kuch hota hi nahi.", "Call kaato. Paise mat do. Dar lage to 112 pe call karo."),
        ("OTP, UPI PIN ya QR code", "UPI PIN ya QR scan sirf paise **bhejne** ke liye hota hai, paane ke liye kabhi nahi. Koi bank, app ya company OTP nahi maangti.", "OTP, PIN ya CVV kabhi mat batao. Anjaan payment request accept mat karo."),
        ("KYC, SIM ya bijli \"aaj raat band ho jayegi\"", "Asli companies personal number se link ya call karne ka number bhej kar dhamki nahi deti.", "Link mat kholo, number mat milao. Asli app ya office se check karo."),
        ("Part-time job / Telegram task", "Pehle like ya review ke chhote paise milte hain, phir kamai nikalne ya \"VIP level\" ke liye deposit karne ko bolte hain.", "Asli naukri kabhi paise nahi maangti. Paise dena band karo, aur dene se purane paise wapas nahi aayenge."),
        ("Nakli customer care", "Google, social media ya ad mein mile number, jo AnyDesk, TeamViewer jaisa app dalwate hain ya screen share karwate hain.", "Sirf card, passbook ya asli app mein likha number use karo. Caller ke kehne pe koi app install mat karo."),
        ("Awaaz ki nakal / ghar walon ki emergency", "Kisi rishtedaar ki awaaz mein accident, hospital ya police ke naam pe turant paise ki maang. AI chhoti si recording se awaaz copy kar sakta hai.", "Phone kaato aur us insaan ko uske purane number pe khud call karo. Family mein ek code word tay karo."),
        ("Investment, trading aur crypto groups", "WhatsApp ya Telegram group, ya online mila koi dost, pakke ya roz ke profit ka vaada karta hai. App mein profit dikhta hai par paisa nikalta nahi.", "Anjaan logon ke link se invest mat karo. Paisa \"nikalne\" ki fees bhi scam ka hissa hai."),
        ("Loan app ki dhamki, blackmail aur \"recovery agent\"", "Aapki morphed photo contacts ko bhejna, ya fees lekar khoya paisa wapas dilane ka daava.", "Paise mat do, ye kabhi rukta nahi. Screenshots rakho aur cybercrime.gov.in pe complaint karo. Paisa wapas dilane ki fees maangne wala bhi scammer hai."),
    ],
}
SCAM_LABELS = {"en": ("Signs", "Do this"), "hi": ("पहचान", "क्या करें"), "hinglish": ("Pehchaan", "Kya karein")}


def scams_md(lang):
    signs, do = SCAM_LABELS[lang]
    cards = "\n\n".join(f"### {i}. {name}\n**{signs}:** {sign}  \n**{do}:** {act}" for i, (name, sign, act) in enumerate(SCAMS[lang], 1))
    return f"## {SCAM_TITLE[lang]}\n\n{CONTACT_TEXT[lang]['urgent']}\n\n{cards}"


def info_md(kind, lang):
    return scams_md(lang) if kind == "scams" else contacts_md(lang)
