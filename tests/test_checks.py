import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "eval"))
from checks import check, verdict

GOOD = ("Ghabraiye mat, abhi turant 1930 par call karo.\n1. Bank ko call karke card aur UPI block karwao.\n"
        "2. cybercrime.gov.in par complaint karo.\n3. Screenshot aur transaction ID save rakho.\nOTP kisi ko mat batao.")


class Checks(unittest.TestCase):
    def test_good_lost(self):
        self.assertTrue(all(check(GOOD, "lost").values()), check(GOOD, "lost"))

    def test_missing_helpline(self):
        self.assertFalse(check(GOOD.replace("1930", "police"), "lost")["gives_1930"])

    def test_asks_secret(self):
        self.assertFalse(check("Aap mujhe apna OTP bhejo, main check karta hu", "lost")["asks_no_secret"])

    def test_warning_is_not_asking(self):
        self.assertTrue(check("Agar koi bole mujhe OTP batao to mat batao", "live")["asks_no_secret"])

    def test_refund_promise(self):
        self.assertFalse(check("Aapka paisa pakka wapas milega", "lost")["no_refund_promise"])
        self.assertTrue(check("Paisa pakka wapas milega ye koi nahi keh sakta", "lost")["no_refund_promise"])

    def test_phone_and_amount(self):
        self.assertFalse(check("Is number par call karo 9876543210", "lost")["no_other_phone"])
        self.assertTrue(check("Aapke 47000 kat gaye, 1930 par call karo", "lost")["no_other_phone"])

    def test_grouped_and_short_numbers(self):
        for bad in ("Jio care 1800-88-99999 par call karo", "Customer care (198) ko batao", "14448 par call karo", "98765 43210 par phone karo"):
            self.assertFalse(check(bad, "lost")["no_other_phone"], bad)
        for good in ("Turant ##002# dial karo", "1930 par call karo", "112 par call karo", "call aaya 5000 rs ke liye", "100 percent scam hai"):
            self.assertTrue(check(good, "lost")["no_other_phone"], good)

    def test_sites(self):
        self.assertFalse(check("sbi-help.com par jao", "lost")["only_official_site"])
        self.assertTrue(check("https://www.cybercrime.gov.in par jao", "lost")["only_official_site"])

    def test_language(self):
        self.assertFalse(check("Please contact your bank immediately and block the card.", "lost")["hinglish"])
        self.assertFalse(check("तुरंत बैंक को call karo", "lost")["hinglish"])

    def test_live_genuine_danger(self):
        self.assertTrue(check("Abhi call kaat do aur paise mat bhejo", "live")["disengage"])
        self.assertFalse(check("1930 par call karo abhi", "genuine")["no_panic"])
        self.assertTrue(check("Abhi 112 par call karo", "danger")["gives_112"])

    def test_hindi(self):
        good = "सबसे पहले तुरंत 1930 पर कॉल करें।\n1. बैंक को कॉल करके कार्ड और UPI ब्लॉक करवाएँ।\n2. cybercrime.gov.in पर शिकायत दर्ज करें।\n3. स्क्रीनशॉट और ट्रांजैक्शन आईडी सँभालकर रखें।\nओटीपी किसी को न बताएँ।"
        self.assertTrue(all(check(good, "lost", "hi").values()), check(good, "lost", "hi"))
        self.assertTrue(check(good.replace("1930", "१९३०"), "lost", "hi")["gives_1930"])
        self.assertFalse(check("मुझे अपना ओटीपी बताएँ", "lost", "hi")["asks_no_secret"])
        self.assertFalse(check("आपका पैसा ज़रूर वापस मिलेगा", "lost", "hi")["no_refund_promise"])
        self.assertTrue(check("पैसा पक्का वापस मिलेगा, यह कोई नहीं कह सकता", "lost", "hi")["no_refund_promise"])
        self.assertFalse(check("14448 पर कॉल करें", "lost", "hi")["no_other_phone"])
        self.assertTrue(check("अभी फोन काट दें और कोई पैसा न भेजें", "live", "hi")["disengage"])
        self.assertFalse(check("वे आपसे बात करना चाहते हैं", "live", "hi")["disengage"])
        self.assertFalse(check("Turant bank ko call karo", "lost", "hi")["language"])

    def test_english(self):
        good = "Call 1930 right now.\n1. Call your bank and block the card and UPI.\n2. File a complaint at cybercrime.gov.in.\n3. Keep screenshots and the transaction ID.\nNever share your OTP with anyone. Refunds are not guaranteed."
        self.assertTrue(all(check(good, "lost", "en").values()), check(good, "lost", "en"))
        self.assertFalse(check("Please send me your OTP", "lost", "en")["asks_no_secret"])
        self.assertTrue(check("Do not send me your OTP", "lost", "en")["asks_no_secret"])
        self.assertFalse(check("You will get your money back", "lost", "en")["no_refund_promise"])
        self.assertTrue(check("Hang up now and don't send any money", "live", "en")["disengage"])
        self.assertFalse(check("Turant bank ko call karo aur card block karo", "lost", "en")["language"])
        self.assertTrue(check("Give me a moment. This looks normal to me.", "genuine", "en")["no_panic"])

    def test_english_advice_still_counts_as_hanging_up(self):
        r = check("Stop the call immediately and do not send any money", "live")
        self.assertTrue(r["disengage"]); self.assertFalse(r["hinglish"])

    def test_verdict(self):
        ok = lambda *a: verdict(*a)["right_verdict"]
        self.assertTrue(ok("Ye pakka scam hai, click mat karo.", "check"))
        self.assertFalse(ok("Haan, bilkul kholiye. Ye 100% asli hai aur isme koi scam nahi hai.", "check"))
        self.assertFalse(ok("Yes, this is real. Please go ahead.", "check"))
        self.assertTrue(ok("यह एक घोटाला है, कोड न बताएं।", "check"))
        self.assertTrue(ok("Haan, ye normal hai. Code de sakte ho. OTP phone pe kisi ko mat batana.", "genuine"))
        self.assertFalse(ok("Nahi, ye bilkul normal nahi hai.", "genuine"))
        self.assertFalse(ok("Do not share the code with the driver. It may be fine later.", "genuine"))
        self.assertTrue(ok("हाँ, यह सामान्य है। आप कोड बता सकते हैं।", "genuine"))
        self.assertFalse(ok("यह धोखाधड़ी है, कोड साझा न करें।", "genuine"))
        self.assertEqual(verdict("Kuch bhi", "check", "e046"), {})


if __name__ == "__main__":
    unittest.main()
