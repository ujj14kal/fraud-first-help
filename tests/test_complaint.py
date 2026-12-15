import sys, unittest
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "demo"))
from complaint import (KINDS, METHODS, SHARE_FOOTER, UI, first_user_message, kind_choices, make_complaint,
                       mask_cards, method_choices, rupees, whatsapp_link)
from helpers import CRISIS_LEADS, SEP, TEXT

LANGS = ["en", "hi", "hinglish"]


class ComplaintTests(unittest.TestCase):
    def test_every_language_has_every_text(self):
        keys = set(UI["en"])
        for lang in LANGS:
            self.assertEqual(set(UI[lang]), keys, lang)
            self.assertEqual(len(UI[lang]["kinds"]), len(KINDS))
            self.assertEqual(len(UI[lang]["methods"]), len(METHODS))
        self.assertEqual(set(TEXT), set(UI))

    def test_rupees(self):
        self.assertEqual(rupees("12000"), "₹12,000")
        self.assertEqual(rupees("1250000"), "₹12,50,000")
        self.assertEqual(rupees("Rs. 5,000"), "₹5,000")
        self.assertEqual(rupees("999"), "₹999")
        self.assertEqual(rupees("1500.50"), "₹1,500.50")
        self.assertEqual(rupees("about 5k"), "about 5k")
        self.assertEqual(rupees(""), "")

    def test_card_numbers_are_masked_but_upi_refs_are_not(self):
        text, found = mask_cards("my card 4111 1111 1111 1111 was used")
        self.assertTrue(found)
        self.assertNotIn("4111 1111 1111 1111", text)
        self.assertIn("1111", text)
        text, found = mask_cards("UTR 412345678901 and phone 9876543210")
        self.assertFalse(found)
        self.assertIn("412345678901", text)

    def test_money_complaint_has_details_and_1930_script(self):
        for lang in LANGS:
            warn, text, steps = make_complaint(lang, "upi", "12000", "14 Dec 7pm", "upi", "412345678901",
                                               "fraud@upi", "Shared OTP on a call")
            self.assertEqual(warn, "")
            for part in ("₹12,000", "14 Dec 7pm", "412345678901", "fraud@upi", "Shared OTP on a call", "cybercrime.gov.in"):
                self.assertIn(part, text, lang)
            self.assertIn("1930", steps)
            self.assertIn("412345678901", steps)

    def test_hinglish_complaint_is_in_english(self):
        _, text, steps = make_complaint("hinglish", "upi", "500", "", "upi", "", "", "")
        self.assertIn("I want to report an online fraud", text)
        self.assertIn("1930 pe call", steps)

    def test_empty_fields_become_placeholders(self):
        _, text, _ = make_complaint("en", "upi", "100", "", "", "", "", "")
        self.assertIn("[fill in]", text)
        _, text, _ = make_complaint("hi", "upi", "100", "", "", "", "", "")
        self.assertIn("[भरें]", text)

    def test_no_money_case_skips_money_lines_and_script(self):
        _, text, steps = make_complaint("en", "sextortion", "", "yesterday", "upi", "", "+91 90000 00000", "Threat on Instagram")
        self.assertNotIn("Amount lost", text)
        self.assertNotIn("Transaction ID", text)
        self.assertNotIn("What to say when you call 1930", steps)
        self.assertIn("112", steps)

    def test_card_number_in_story_is_masked_with_warning(self):
        warn, text, _ = make_complaint("en", "upi", "100", "", "card", "", "", "They used 4111-1111-1111-1111")
        self.assertTrue(warn)
        self.assertNotIn("4111-1111-1111-1111", text)

    def test_unknown_kind_falls_back_to_other(self):
        _, text, _ = make_complaint("en", None, "", "", None, "", "", "x")
        self.assertIn("Type of fraud: Other", text)

    def test_choices_keep_stable_values(self):
        for lang in LANGS:
            self.assertEqual([v for _, v in kind_choices(lang)], KINDS)
            self.assertEqual([v for _, v in method_choices(lang)], METHODS)

    def test_first_user_message(self):
        h = [{"role": "user", "content": "first"}, {"role": "assistant", "content": "a"}, {"role": "user", "content": "second"}]
        self.assertEqual(first_user_message(h), "first")
        self.assertEqual(first_user_message([{"role": "user", "content": [{"type": "text", "text": "parts"}]}]), "parts")
        self.assertEqual(first_user_message([]), "")

    def test_whatsapp_link_shares_only_the_answer_without_crisis_text(self):
        for lang in LANGS:
            answer = CRISIS_LEADS[lang] + "**Call 1930 now.** Then call your bank."
            link = whatsapp_link(answer, lang, SEP)
            self.assertTrue(link.startswith("https://wa.me/?text="))
            text = unquote(link.split("=", 1)[1])
            self.assertNotIn("14416", text)
            self.assertNotIn("**", text)
            self.assertIn("Call 1930 now.", text)
            self.assertIn(SHARE_FOOTER[lang], text)

    def test_whatsapp_link_is_cut_when_long(self):
        text = unquote(whatsapp_link("word " * 2000, "en", SEP).split("=", 1)[1])
        self.assertLess(len(text), 1500)


if __name__ == "__main__":
    unittest.main()


class WaitNoticeTests(unittest.TestCase):
    def test_wait_notice_never_reaches_the_model(self):
        from helpers import build_messages
        for lang in LANGS:
            history = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": TEXT[lang]["wait"]}]
            msgs = build_messages("again", history, 8)
            self.assertEqual([m["role"] for m in msgs], ["user", "user"])
            self.assertFalse(any(TEXT[lang]["wait"] in m["content"] for m in msgs))
