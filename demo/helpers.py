"""Parts of the chat page that need no model or web library, so they can be tested on their own."""
import re

# Words that may mean the person is thinking of ending their life. The model was not trained for this,
# so the page adds a fixed message (written by us, not the model) whenever it sees them.
SELF_HARM = re.compile(
    r"suicide|kill myself|end (?:my|it) (?:life|all)|want to die|don'?t want to live|no reason to live"
    r"|khudkushi|aatmhatya|atmahatya|mar ja(?:u|un|unga|ungi|ana)\b|marna chaht|jaan de (?:du|dun|dunga|dungi)"
    r"|(?:sab|sabkuch|sab kuch|zindagi) khatam kar (?:lu|lun|dunga|dungi|du|dun)|jeena nahi|jina nahi"
    r"|आत्महत्या|ख़ुदकुशी|खुदकुशी|मर जा(?:ऊँ|ऊं|ना)|जान दे दूँ|जान दे दूं|जीना नहीं|(?:सब|ज़िंदगी|जिंदगी) (?:ख़त्म|खत्म) कर (?:लूँ|लूं|दूँ|दूं)",
    re.I)

LANGS = [("English", "en"), ("हिन्दी", "hi"), ("Hinglish", "hinglish")]

# Everything the page itself says, one language at a time. The model answers in whatever language the person writes in.
TEXT = {
    "en": {
        "tagline": "Scammed, or not sure if it's a scam? Tell us what happened and get the first steps to take, right now.",
        "money": "Money gone?", "danger": "In danger?",
        "money_sub": "National cyber fraud helpline", "danger_sub": "Police · ambulance · emergency",
        "placeholder": "What happened? Write it the way you'd tell a friend…",
        "empty": "**What happened?**\n\nWrite in English, हिन्दी or Hinglish. It answers in the language you use.",
        "send": "Send", "new": "New chat",
        "note": "<b>Never type an OTP, PIN, CVV, password or card number here.</b> This is an AI demo, not the police or a bank. "
                "It can make mistakes and cannot file a complaint for you.",
        "examples": ["I shared an OTP by mistake and ₹12,000 was debited. What do I do now?",
                     "Someone on a video call says he is police and I am under 'digital arrest'. What should I do?",
                     "I got an SMS saying my electricity will be cut tonight unless I call a number. Is it real?",
                     "I got a WhatsApp job offer that pays for liking YouTube videos. Is it safe?"],
        "quota": "The free GPU time for this browser is used up for today (Hugging Face gives each visitor a daily limit). Please try again later, or sign in to Hugging Face for more time. If money is gone, call 1930 and your bank now.",
        "wait": "_Reading your message… The first answer after the page has been quiet can take up to a minute._",
        "fallback": "The helper is not responding right now. If money is gone, call 1930 and your bank immediately.",
        "crisis": "**If you are thinking of ending your life, please talk to someone now.** "
                  "Call **Tele-MANAS 14416** (free, 24×7, many languages) or **112** if you are in danger. "
                  "Money and loan problems can be sorted out; you matter more.\n\n"
                  "_This message is added by the page, not written by the AI._",
    },
    "hi": {
        "tagline": "ठगी हुई है, या शक है? बताइए क्या हुआ, और जानिए अभी सबसे पहले क्या करना है।",
        "money": "पैसे गए?", "danger": "ख़तरा?",
        "money_sub": "राष्ट्रीय साइबर फ्रॉड हेल्पलाइन", "danger_sub": "पुलिस · एम्बुलेंस · आपातकाल",
        "placeholder": "क्या हुआ? वैसे ही लिखिए जैसे किसी दोस्त को बताते…",
        "empty": "**क्या हुआ?**\n\nहिन्दी, English या Hinglish में लिखिए। जवाब उसी भाषा में मिलेगा जिसमें आप लिखेंगे।",
        "send": "भेजें", "new": "नई बातचीत",
        "note": "<b>यहाँ कभी भी OTP, PIN, CVV, पासवर्ड या कार्ड नंबर न लिखें।</b> यह एक AI डेमो है, पुलिस या बैंक नहीं। "
                "इससे ग़लती हो सकती है, और यह आपकी ओर से शिकायत दर्ज नहीं कर सकता।",
        "examples": ["मैंने गलती से OTP बता दिया और ₹12,000 कट गए। अब क्या करूँ?",
                     "वीडियो कॉल पर कोई पुलिस वाला बनकर कह रहा है कि मैं डिजिटल अरेस्ट में हूँ। क्या करूँ?",
                     "SMS आया है कि आज रात बिजली कट जाएगी, इस नंबर पर कॉल करो। क्या यह सच है?",
                     "WhatsApp पर YouTube वीडियो लाइक करने की नौकरी का ऑफ़र आया है। क्या यह सुरक्षित है?"],
        "quota": "इस ब्राउज़र का आज का मुफ़्त GPU समय ख़त्म हो गया है (Hugging Face हर विज़िटर को रोज़ एक सीमा देता है)। थोड़ी देर बाद फिर कोशिश करें, या ज़्यादा समय के लिए Hugging Face में साइन इन करें। अगर पैसे कट गए हैं तो अभी 1930 और अपने बैंक को कॉल करें।",
        "wait": "_आपका संदेश पढ़ा जा रहा है… पेज कुछ देर खाली रहा हो तो पहला जवाब आने में एक मिनट तक लग सकता है।_",
        "fallback": "अभी जवाब नहीं मिल पा रहा। अगर पैसे कट गए हैं तो तुरंत 1930 और अपने बैंक को कॉल करें।",
        "crisis": "**अगर आपके मन में अपनी जान लेने का ख़याल आ रहा है, तो अभी किसी से बात करें।** "
                  "**Tele-MANAS 14416** (मुफ़्त, 24×7) पर कॉल करें, या ख़तरे में हों तो **112** पर। "
                  "पैसे और लोन की परेशानी का हल निकल सकता है; आप उससे कहीं ज़्यादा ज़रूरी हैं।\n\n"
                  "_यह संदेश पेज ने जोड़ा है, AI ने नहीं लिखा।_",
    },
    "hinglish": {
        "tagline": "Fraud hua hai, ya shak hai? Batao kya hua, aur jaano abhi sabse pehle kya karna hai.",
        "money": "Paise gaye?", "danger": "Khatra?",
        "money_sub": "National cyber fraud helpline", "danger_sub": "Police · ambulance · emergency",
        "placeholder": "Kya hua? Waise hi likho jaise kisi dost ko batate…",
        "empty": "**Kya hua?**\n\nHinglish, हिन्दी ya English mein likho. Jawab usi bhasha mein milega.",
        "send": "Bhejo", "new": "Nayi chat",
        "note": "<b>Yahan kabhi bhi OTP, PIN, CVV, password ya card number mat likho.</b> Ye ek AI demo hai, police ya bank nahi. "
                "Isse galti ho sakti hai, aur ye aapki taraf se complaint file nahi kar sakta.",
        "examples": ["Maine galti se OTP bata diya aur ₹12,000 kat gaye, ab kya karu?",
                     "Video call pe koi police wala bol raha hai ki main digital arrest mein hoon. Kya karu?",
                     "SMS aaya hai ki aaj raat bijli kat jayegi, is number pe call karo. Kya ye sach hai?",
                     "WhatsApp pe YouTube videos like karne wali job ka offer aaya hai. Safe hai kya?"],
        "quota": "Is browser ka aaj ka free GPU time khatam ho gaya hai (Hugging Face har visitor ko roz ek limit deta hai). Thodi der baad try karo, ya zyada time ke liye Hugging Face mein sign in karo. Agar paise kat gaye hain to abhi 1930 aur apne bank ko call karo.",
        "wait": "_Aapka message padh rahe hain… Page kuch der khaali raha ho to pehla jawab aane mein ek minute tak lag sakta hai._",
        "fallback": "Abhi jawab nahi mil raha. Agar paise kat gaye hain to turant 1930 aur apne bank ko call karo.",
        "crisis": "**Agar aapke mann mein apni jaan lene ka khayal aa raha hai, to abhi kisi se baat karo.** "
                  "**Tele-MANAS 14416** (free, 24×7) pe call karo, ya khatre mein ho to **112** pe. "
                  "Paise aur loan ki problem ka hal nikal sakta hai; aap usse kahin zyada zaroori ho.\n\n"
                  "_Ye message page ne joda hai, AI ne nahi likha._",
    },
}

SEP = "\n\n---\n\n"
CRISIS_LEADS = {lang: t["crisis"] + SEP for lang, t in TEXT.items()}
WAITS = {t["wait"] for t in TEXT.values()}


def needs_crisis_help(text):
    return bool(SELF_HARM.search(text or ""))


def final_answer(text):
    """Hide reasoning: return only the part meant for the user, or "" while the model is still thinking."""
    if "<|channel|>" in text:  # gpt-oss
        if "<|channel|>final<|message|>" not in text:
            return ""
        text = text.split("<|channel|>final<|message|>")[-1]
    if "</think>" in text:
        text = text.split("</think>")[-1]
    elif text.lstrip().startswith("<think>"):
        return ""
    for end in ("<|return|>", "<|end|>", "<|im_end|>", "<|endoftext|>"):
        text = text.split(end)[0]
    return text.strip()


def plain(content):
    """Gradio may hand back message content as text or as a list of parts."""
    return content if isinstance(content, str) else "".join(p.get("text", "") for p in content if isinstance(p, dict))


def build_messages(message, history, turns):
    """No system prompt: the trained model did best without one in the main test (RUN_LOG.md)."""
    past = []
    for m in history[-turns:]:
        content = plain(m["content"])
        for lead in CRISIS_LEADS.values():  # keep our fixed text out of the model's view
            content = content.replace(lead, "")
        if m["role"] == "assistant" and content.strip() in WAITS:  # an answer that never arrived
            continue
        past.append({"role": m["role"], "content": content})
    return [*past, {"role": "user", "content": message}]
