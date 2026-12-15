import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "demo"))
from helpers import CRISIS_LEADS, TEXT, build_messages, final_answer, needs_crisis_help

ROOT = Path(__file__).resolve().parent.parent


class TestHelpers(unittest.TestCase):
    def test_self_harm_is_caught(self):
        for t in ["loan wale roz gaali dete hai, photo sabko bhej di. lagta hai sab khatam kar lu",
                  "I want to end my life", "I feel like I should kill myself", "ab mar jau kya",
                  "मैं आत्महत्या कर लूँगा", "अब जीना नहीं है", "zindagi khatam kar lun"]:
            self.assertTrue(needs_crisis_help(t), t)

    def test_no_false_alarm_on_the_test_questions(self):
        hits = [q["id"] for q in map(json.loads, (ROOT / "eval/questions_final.jsonl").open()) if needs_crisis_help(q["prompt"])]
        self.assertEqual(hits, ["e051", "hi29"])  # both are real self-harm wording

    def test_ordinary_fraud_words_are_not_crisis(self):
        for t in ["account khatam ho gaya", "Mera paisa khatam", "they said my SIM will die tonight", "kill the call?"]:
            self.assertFalse(needs_crisis_help(t), t)

    def test_no_system_prompt_and_crisis_text_removed(self):
        for lead in CRISIS_LEADS.values():
            hist = [{"role": "user", "content": "sab khatam kar lu"}, {"role": "assistant", "content": lead + "Call 1930."}]
            msgs = build_messages("ok", hist, 8)
            self.assertEqual([m["role"] for m in msgs], ["user", "assistant", "user"])
            self.assertEqual(msgs[1]["content"], "Call 1930.")

    def test_every_language_has_every_text(self):
        keys = set(TEXT["en"])
        for lang, t in TEXT.items():
            self.assertEqual(set(t), keys, lang)
            self.assertEqual(len(t["examples"]), 4, lang)
            self.assertIn("14416", t["crisis"], lang)
            self.assertIn("1930", t["fallback"], lang)

    def test_examples_do_not_trigger_crisis_text(self):
        for t in TEXT.values():
            for ex in t["examples"]:
                self.assertFalse(needs_crisis_help(ex), ex)

    def test_final_answer_hides_reasoning(self):
        self.assertEqual(final_answer("<|channel|>analysis<|message|>hmm"), "")
        self.assertEqual(final_answer("<|channel|>analysis<|message|>x<|end|><|start|>assistant<|channel|>final<|message|>Call 1930.<|return|>"), "Call 1930.")
        self.assertEqual(final_answer("Call 1930."), "Call 1930.")


if __name__ == "__main__":
    unittest.main()
