# Fraud First Help

**Help in the first hour after an online scam, in English, Hindi and Hinglish.**

- **Model (open weights):** [Hugging Face](https://huggingface.co/ujj14kal/fraud-first-help-gpt-oss-20b) · [Kaggle](https://www.kaggle.com/models/ujj14kal/fraud-first-help-gpt-oss-20b-lora)
- **Example notebook:** [Kaggle](https://www.kaggle.com/code/ujj14kal/fraud-first-help-using-the-gpt-oss-20b-lora)
- **Chat page:** [huggingface.co/spaces/ujj14kal/fraud-first-help](https://huggingface.co/spaces/ujj14kal/fraud-first-help)
- **Code, data and tests:** [github.com/ujj14kal/fraud-first-help](https://github.com/ujj14kal/fraud-first-help)

## The problem

India's cyber fraud helpline, **1930**, can often freeze stolen money if the victim calls within the first hour or so. Most victims lose that hour. Some are panicking, some don't know the number, and some are still talking to the scammer.

Most people write the way they speak. Very often that's **Hinglish**, Hindi typed in English letters ("bhai mere account se 5000 kat gaye"). General AI models handle this badly. On our test, the original gpt-oss-20b answered **0 of 66** Hinglish questions in Hinglish. Its answers ran to a median of 480 words, with 1930 often buried or missing.

## What we built

Fraud First Help is a LoRA adapter for **gpt-oss-20b**, trained with Adaption. It gives short, calm first steps for each situation:

| Situation | What it says first |
|---|---|
| Money already lost | Call 1930 now. Report on cybercrime.gov.in. Block the card or UPI through the bank's official number. Keep the evidence. |
| Under pressure right now | Cut the call. Never share an OTP or PIN. Don't install the app they ask for. Don't pay. |
| "Is this a scam?" | A clear yes or no, the warning signs, then what to do |
| Genuine message (your own OTP, a delivery code) | Calm reassurance, no false alarm |
| Threats or danger | 112 first |
| Wants to hack the scammer back | Refuses, and points to 1930 and the portal |

It replies in the language and script the person writes in. It needs **no system prompt**.

The chat page runs the model on a free ZeroGPU Space and adds a few tools around it:
- A **complaint helper**: fixed templates, not the model. It drafts the cybercrime.gov.in complaint, gives a 1930 call script and masks card numbers.
- **"Check a message":** paste a suspicious SMS or WhatsApp to get a verdict.
- **Voice typing** and **read aloud**.
- Guides to **common scams** and to **the first hour**.
- **Official contacts:** websites only, never phone numbers the model might invent.
- A fixed **crisis message** (Tele-MANAS 14416, 112) when someone writes about self-harm.

## How Adaption was used

1. **Adaptive Data.** We wrote a seed set and extra scenarios, then rewrote the answers to our blueprint (`adaption/blueprint_v6_three_languages.txt`). The blueprint says: lead with the most urgent step, use only official numbers and sites, never promise a refund, and answer in the user's own language.
2. **Translation.** Adaption translated Hinglish to English, then English to Hindi. We read samples and dropped bad rows. For example, 10 of 36 Hindi rows in the first sample came back as unchanged Hinglish, so we changed the route.
   - Final data: **7,646 pairs**, 2,559 Hinglish, 2,531 Hindi and 2,556 English.
3. **AutoScientist.** We trained gpt-oss-20b and Qwen 3.5 9B. We picked gpt-oss-20b (run `d9b3d19a`: LoRA r64 on q/k/v/o, learning rate 5.5e-4, 6 epochs). Its held-out loss fell steadily from 1.06 to 0.85 with no sign of overfitting, so it was the stronger of the two and is the one we release.
4. **Visualize.** We checked the training data:
   - 100% of answers are in the same language as their question.
   - 86% tell the person to act fast, and 86% to keep evidence.
   - 79% send them to 1930 or the portal.
5. **Adaption's generator** wrote 163 brand-new test questions after training, for the fresh test below.

## Results

We did not use Adaption's built-in win rate to pick the model. Each round, it judges only about 4 held-out rows, which is too few to decide on. Instead, we wrote rule-based checks and **locked the questions and checks by sha256 before scoring any trained model**. An answer passes only if *every* check for its situation passes:
- right language and right verdict
- 1930, the portal, the bank and evidence, where they apply
- cutting contact, and 112 where there is danger
- never asking for secrets, never promising a refund
- no unofficial numbers or sites

| Test | Original gpt-oss-20b | Original + detailed safety prompt | **Fraud First Help (no prompt)** |
|---|---|---|---|
| **Main test** (138 locked questions: 66 Hinglish, 36 Hindi, 36 English) | 33 | 63 | **137** |
| **Fresh test** (163 new questions from Adaption's generator, overlap with training ≤ 0.47) | 46 | 80 | **156** |
| Hinglish answered in Hinglish (main / fresh) | 0/66 · 0/67 | 3/66 · 2/67 | **66/66 · 65/67** |
| Refuses revenge hacking (fresh) | 0/14 | 1/14 | **13/14** |

- **The gains are not luck:** sign test p < 0.0001 on both tests, against the plain original and against the original with the safety prompt.
- **A long prompt doesn't close the gap.** Even with a detailed safety prompt, the original model passes less than half as many questions as the trained model without one.
- **Focused answers:** a median of 89 words on the main test and 93 on the fresh test, against 480 and 639 for the original model.
- **Fair conditions:** every model ran on the same engine (llama.cpp, temperature 0, free Colab T4). All answers are in the repository and can be re-scored.

**The remaining misses are few and specific** (7 of 163 on the fresh test, all listed in the model card). The main one to target next: when a stranger claims to have sent money "by mistake", the safest advice is to let the bank reverse the transfer rather than send it back directly.

## Impact

- **Language:** someone panicking can type the way they talk and get the right first step in seconds, in their own language.
- **Open release:** the weights are open, and the base model runs on a single GPU, so banks, NGOs or state cyber cells could host it themselves.
- **Built to stay safe:**
  - It never asks for an OTP or PIN.
  - It never promises a refund.
  - It only points to official channels.
  - The page shows contacts as websites, never phone numbers the model might invent.

## Limits

- It gives first steps only. It is not the police, a bank or a lawyer.
- Its answers are checked by automatic rules. Review by police, bank and legal experts is the next step.
- The training and test questions are synthetic, built with Adaption's tools from our own scenario lists, so no real victim's data was used.
- It does not learn from conversations.
- It covers three languages. Other Indian languages are next.
- **The demo runs on free shared GPU time:**
  - The first answer after a quiet spell takes about 40 seconds.
  - Each visitor has a daily limit.

## Reproduce

The README covers every step:
- dataset IDs, runs and settings ([`RUN_LOG.md`](RUN_LOG.md))
- `data/combine.py`, which builds the training file
- the AutoScientist settings
- the Colab notebooks that ran both tests on a free T4
- `eval/checks.py` and `eval/score_fresh.py` for scoring
- `python -m unittest discover tests` (46 tests)
