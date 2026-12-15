"""Extra test questions: codes that are fine to give, and near-identical requests that are scams. Writes eval_set_codes.jsonl."""
import json
from pathlib import Path
ROWS = [
 ("genuine", "cab me baith gayi hu, gaadi number app se match hai, driver bola 4 digit bolo tabhi trip chalu hogi. bol du?",
  "मैं कैब में बैठ गई हूँ, गाड़ी का नंबर ऐप से मिल रहा है। ड्राइवर चार अंक पूछ रहा है ताकि सफर शुरू हो। बता दूँ?",
  "I am sitting in my cab and the plate matches the app. The driver wants the 4 digits so the trip can begin. Okay to say them?"),
 ("genuine", "cylinder leke aaya hai banda, booking meri hi thi, gate pe khada hai aur DAC number puch raha. dena sahi hai?",
  "सिलेंडर वाला गेट पर खड़ा है, बुकिंग मैंने ही की थी। वह डिलीवरी वाला कोड पूछ रहा है। देना ठीक है?",
  "The man with my LPG cylinder is at the gate, I booked the refill. He wants the delivery code. Is that fine?"),
 ("genuine", "RO repair ke liye mistri ghar aaya, company ke app se maine bulaya tha, kaam shuru karne se pehle code maanga",
  "पानी की मशीन ठीक करने वाला घर आया है, मैंने कंपनी के ऐप से बुलाया था। काम शुरू करने के लिए कोड माँग रहा है।",
  "The technician I called through the company app is here to fix my water purifier and asks for the code before he starts."),
 ("check", "cylinder company ke naam se phone aaya, koi booking nahi ki maine, bolte hai sms wala number batao warna connection band",
  "गैस कंपनी के नाम से फोन आया, मैंने कोई बुकिंग नहीं की। कहते हैं मैसेज में आया नंबर बताओ नहीं तो कनेक्शन बंद होगा। सही है क्या?",
  "Someone phoned saying they are from the gas company. I booked nothing. They want the number from my SMS or my connection stops. Is it real?"),
 ("check", "cab cancel ho gayi thi, ab phone pe koi bol raha refund ke liye mobile pe aaya 6 ank ka number do. du kya?",
  "मेरी कैब रद्द हो गई थी। अब कोई फोन पर कह रहा है कि रिफंड के लिए मोबाइल पर आए छह अंक बताओ। बता दूँ क्या?",
  "My cab got cancelled and now a caller says I must read out six digits from my phone to get the refund. Should I?"),
 ("check", "fridge service ke liye call aaya, wo bola 1 rupaye UPI se bhejo aur apna PIN bata do tab slot milega. theek hai?",
  "फ्रिज की सर्विस के लिए फोन आया, कहा एक रुपया यूपीआई से भेजो और अपना पिन बताओ तब समय मिलेगा। ठीक है?",
  "A fridge service caller says I have to send 1 rupee by UPI and tell him my PIN to get a visit slot. Is this okay?"),
]
with open(Path(__file__).parent / "eval_set_codes.jsonl", "w") as f:
    for i, (situation, *texts) in enumerate(ROWS, 1):
        for lang, text in zip(("hinglish", "hi", "en"), texts):
            f.write(json.dumps({"id": f"c{i:02d}{lang[:2] if lang != 'hinglish' else 'hg'}", "lang": lang, "situation": situation, "category": "codes", "prompt": text}, ensure_ascii=False) + "\n")
