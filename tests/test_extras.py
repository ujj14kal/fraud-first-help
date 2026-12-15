import os, re, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "demo"))
from extras import APPS, BANKS, GOV, X, check_prefill, complaint_file, contacts_md, plain_steps  # noqa: E402
from complaint import make_complaint  # noqa: E402


class ExtrasTests(unittest.TestCase):
    def test_texts_complete(self):
        keys = set(X["en"])
        for lang in ("hi", "hinglish"):
            self.assertEqual(set(X[lang]), keys, lang)

    def test_contacts_are_official_sites_only(self):
        for lang in X:
            md = contacts_md(lang)
            self.assertIn("1930", md)
            self.assertIn("cybercrime.gov.in", md)
            # No phone numbers other than 1930: fake helpline numbers are a scam, so we only link websites.
            numbers = {n for n in re.findall(r"\d{3,}", md)}
            self.assertEqual(numbers, {"1930"}, lang)
        for _, site in BANKS + APPS + GOV["en"]:
            self.assertNotIn("http", site)
            self.assertRegex(site, r"^[a-z0-9.-]+\.(?:com|in|org\.in|co\.in|gov\.in|org)(?:/[a-z/]*)?$")

    def test_check_prefill(self):
        self.assertTrue(check_prefill("", "hi").startswith("क्या यह मैसेज"))
        self.assertTrue(check_prefill("KYC expire", "en").endswith("KYC expire"))
        once = check_prefill("", "hinglish")
        self.assertEqual(check_prefill(once, "hinglish"), once)

    def test_complaint_file(self):
        _, text, steps = make_complaint("en", "upi", "12000", "today", "upi", "123456789012", "", "QR scam")
        path = complaint_file(text, steps)
        self.addCleanup(lambda: (os.remove(path), os.rmdir(os.path.dirname(path))))
        body = Path(path).read_text(encoding="utf-8")
        self.assertIn("₹12,000", body)
        self.assertIn("1930", body)
        self.assertNotIn("**", body)
        self.assertNotIn("> ", body)
        self.assertNotEqual(path, complaint_file(text, steps))  # unique per request

    def test_plain_steps(self):
        self.assertEqual(plain_steps("**Call** [portal](https://x.in)\n> say this"), "Call portal (https://x.in)\nsay this")


if __name__ == "__main__":
    unittest.main()
