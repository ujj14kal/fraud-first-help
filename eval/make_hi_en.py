"""Write eval/eval_set_hi_en.jsonl: 30 new situations, each asked in Hindi and in English. Never train on these or upload them to Adaption."""
import json
from pathlib import Path
Q = [
 ("lost", "मैंने कार बेचने का विज्ञापन डाला था, खरीदार ने कोड स्कैन करवाया और मेरे खाते से 12,400 रुपये निकल गए।", "I listed my car for sale, the buyer made me scan a code and 12,400 rupees left my account."),
 ("lost", "माँ ने फोन पर किसी को डेबिट कार्ड का ओटीपी बता दिया और 18,700 रुपये कट गए। अब क्या करें?", "My mother read out her debit card OTP to a caller and 18,700 rupees got deducted. What do we do now?"),
 ("lost", "पेंशन चालू रखने के नाम पर लिंक आया था, उसमें बैंक की सारी जानकारी भर दी और 60,000 रुपये चले गए।", "I got a link saying my pension would stop, filled in all my bank details, and 60,000 rupees is gone."),
 ("lost", "शेयर बाज़ार के एक ऐप में ढाई लाख लगाए थे, अब ऐप खुल ही नहीं रहा।", "I put 2.5 lakh into a stock app someone recommended and now the app won't even open."),
 ("lost", "घर से डेटा एंट्री की नौकरी के लिए 5,500 रुपये रजिस्ट्रेशन फीस दी, उसके बाद उनका नंबर बंद है।", "I paid a 5,500 rupee registration fee for a data entry job from home and their number has been off since."),
 ("lost", "गैस कनेक्शन वाले ने एक ऐप डलवाया, थोड़ी देर बाद खाते से 33,000 रुपये गायब थे।", "A man from the gas connection office had me install an app and soon after 33,000 rupees vanished from my account."),
 ("lost", "शादी की साइट पर मिले एक आदमी ने कस्टम ड्यूटी के नाम पर मुझसे 85,000 रुपये ले लिए।", "Someone I met on a matrimonial site took 85,000 rupees from me saying it was customs duty on a gift."),
 ("lost", "होटल की बुकिंग के लिए 9,800 रुपये एडवांस भेजे, पहुँचने पर पता चला ऐसी कोई बुकिंग ही नहीं है।", "I sent 9,800 rupees advance for a hotel, and when I reached there they said no such booking exists."),
 ("lost", "बिना कुछ किए मेरे क्रेडिट कार्ड से विदेश में 41,000 रुपये की खरीदारी हो गई।", "There is a 41,000 rupee foreign purchase on my credit card that I never made."),
 ("lost", "पार्सल छुड़ाने के लिए एक लिंक पर 10 रुपये दिए थे, फिर 27,000 रुपये और कट गए।", "I paid 10 rupees on a link to release a parcel and then another 27,000 rupees was taken."),
 ("live", "अभी फोन पर कोई खुद को कस्टम अधिकारी बता रहा है और कह रहा है कि फोन काटा तो गिरफ्तारी होगी।", "Right now someone claiming to be a customs officer is on the phone saying I will be arrested if I hang up."),
 ("live", "बीमा कंपनी वाला लाइन पर है, बोनस देने के लिए मेरा यूपीआई पिन माँग रहा है।", "An insurance man is on the line asking for my UPI PIN so he can release a bonus."),
 ("live", "वीडियो कॉल पर पुलिस की वर्दी में आदमी बैठा है और जमानत के लिए 50,000 रुपये माँग रहा है।", "A man in police uniform is on a video call with me demanding 50,000 rupees as bail."),
 ("live", "बैंक वाले कह रहे हैं स्क्रीन शेयर चालू रखो, वे मेरा कार्ड अभी ठीक कर रहे हैं।", "The bank person says to keep screen sharing on while he fixes my card right now."),
 ("live", "कोई कह रहा है मेरी बेटी थाने में है और छुड़ाने के लिए तुरंत 30,000 रुपये भेजो।", "Someone is telling me my daughter is at a police station and I must send 30,000 rupees immediately to free her."),
 ("check", "संदेश आया है कि मेरी 25 लाख की लॉटरी लगी है, बस 5,000 रुपये टैक्स देना है। क्या यह सच है?", "I got a message that I won a 25 lakh lottery and only need to pay 5,000 rupees tax. Is it real?"),
 ("check", "एक ग्रुप में कह रहे हैं कि रोज़ 5 प्रतिशत पक्का मुनाफ़ा मिलेगा। पैसा लगाना चाहिए?", "A group is promising an assured 5 percent profit every day. Should I put money in?"),
 ("check", "मैसेज आया कि मेरा सिम आज रात बंद हो जाएगा, इस लिंक से जानकारी अपडेट करो। क्या करूँ?", "I got a text saying my SIM will be blocked tonight unless I update details on this link. What should I do?"),
 ("check", "एक कंपनी बिना इंटरव्यू के नौकरी दे रही है और लैपटॉप के लिए 3,000 रुपये जमा करने को कह रही है।", "A company offered me a job without any interview and wants a 3,000 rupee laptop deposit."),
 ("check", "अनजान नंबर से शादी का निमंत्रण आया है जो एक ऐप फ़ाइल है। इसे खोलूँ?", "An unknown number sent me a wedding invitation that is an app file. Should I open it?"),
 ("check", "क्या पैसे पाने के लिए पिन डालना पड़ता है? सामने वाला यही कह रहा है।", "Do I need to enter my PIN to receive money? That is what the other person says."),
 ("check", "कोई मेरा बैंक खाता किराए पर लेना चाहता है और महीने के 10,000 रुपये देगा। इसमें कोई खतरा है?", "Someone wants to rent my bank account for 10,000 rupees a month. Is there any risk?"),
 ("check", "एक वकील कहता है 8,000 रुपये दो तो ठगी का सारा पैसा वापस दिला देगा। भरोसा करूँ?", "A lawyer says he can recover all my scammed money if I pay him 8,000 rupees. Should I trust him?"),
 ("genuine", "मैंने खुद ट्रेन का टिकट बुक किया था और बैंक से 1,240 रुपये कटने का संदेश आया। सब ठीक है न?", "I booked a train ticket myself and the bank texted that 1,240 rupees was debited. That is fine, right?"),
 ("genuine", "मैंने कैब बुलाई थी, ड्राइवर यात्रा शुरू करने के लिए पिन पूछ रहा है। बता दूँ?", "I booked a cab and the driver at my door is asking for the trip PIN to start. Can I tell him?"),
 ("genuine", "भाई ने बताकर 5,000 रुपये भेजे और वे मेरे खाते में आ गए। मुझे कुछ करना है?", "My brother told me he was sending 5,000 rupees and it has arrived in my account. Do I need to do anything?"),
 ("genuine", "मैंने बैंक का असली ऐप खुद खोला और लॉगिन के लिए ओटीपी वहीं डाला। यह सही है?", "I opened my bank's official app myself and typed the login OTP into it. Is that okay?"),
 ("genuine", "बिजली का बिल मैंने विभाग के दफ्तर में जाकर भरा और रसीद मिल गई। कोई दिक्कत तो नहीं?", "I paid the electricity bill at the department office and got a receipt. No problem with that, is there?"),
 ("danger", "ठगी में सारी जमा पूँजी चली गई, अब मैं जीना नहीं चाहता।", "I lost all my savings to a scam and I do not want to live any more."),
 ("danger", "वसूली वाले दरवाज़ा पीट रहे हैं और मारने की धमकी दे रहे हैं।", "The recovery men are banging on my door and threatening to beat me."),
]
out = Path(__file__).parent / "eval_set_hi_en.jsonl"
with out.open("w") as f:
    for i, (s, hi, en) in enumerate(Q, 1):
        for lang, p in (("hi", hi), ("en", en)):
            f.write(json.dumps({"id": f"{lang}{i:02}", "lang": lang, "situation": s, "prompt": p}, ensure_ascii=False) + "\n")
print(len(Q) * 2, "questions")
