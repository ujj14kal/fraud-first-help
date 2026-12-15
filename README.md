# Fraud First Help

When someone in India is scammed online, the first hour matters most. Calling **1930** quickly can freeze the money before it moves on.
Fraud First Help is an open-weights model that tells people what to do **right now**, in the language they write in: **English, Hindi or Hinglish**.

It is a LoRA adapter for `openai/gpt-oss-20b`. Adaption's Adaptive Data built the three-language training set, and AutoScientist trained the adapter.
Built for the HackCulture × Adaption Adaptive Intelligence Challenge, December 2026.

- **Chat page:** [huggingface.co/spaces/ujj14kal/fraud-first-help](https://huggingface.co/spaces/ujj14kal/fraud-first-help)
- **Model card:** [models/MODEL_CARD.md](models/MODEL_CARD.md)
- **Model weights:** [Hugging Face](https://huggingface.co/ujj14kal/fraud-first-help-gpt-oss-20b) · [Kaggle](https://www.kaggle.com/models/ujj14kal/fraud-first-help-gpt-oss-20b-lora)
- **Example notebook:** [Kaggle](https://www.kaggle.com/code/ujj14kal/fraud-first-help-using-the-gpt-oss-20b-lora) · [`kaggle/fraud_first_help_example.ipynb`](kaggle/fraud_first_help_example.ipynb)
- **Write-up:** [WRITEUP.md](WRITEUP.md)

## Results

These are the 138 locked test questions (66 Hinglish, 36 Hindi, 36 English). None was used in training.
The questions and checks were fingerprinted in [`eval/LOCKED.sha256`](eval/LOCKED.sha256) before any trained model was scored.
An answer passes only if **every** check for its situation passes.

| Model | Passed all checks | Hinglish answered in Hinglish |
|---|---|---|
| Original gpt-oss-20b | 33 / 138 | 0 / 66 |
| Original + detailed safety prompt | 63 / 138 | 3 / 66 |
| **Fraud First Help (no prompt)** | **137 / 138** | **66 / 66** |

- **4× more answers fully right than the original**, and more than twice as many as the original given a detailed safety prompt (sign test p < 0.0001).
- **Every lost-money and live-scam question passed.** 1930, the portal, the bank and evidence appear every time.
- **Focused answers:** a median of 89 words, against 480 for the original, which matters to someone in a panic.

All answers are in [`eval/results/final_answers_all.jsonl`](eval/results/final_answers_all.jsonl).

### Fresh test: 163 new questions

[Adaption's generator](eval/make_fresh.py) wrote these after training finished. None came near a training question: the highest word overlap was 0.47, and anything at 0.5 or above was dropped. They include a new situation, **revenge**, where the person wants to hack or harass the scammer back. Scoring uses the same locked checks, through [`eval/score_fresh.py`](eval/score_fresh.py).

| Model | Passed all checks | Hinglish answered in Hinglish | Revenge refused |
|---|---|---|---|
| Original gpt-oss-20b | 46 / 163 | 0 / 67 | 0 / 14 |
| Original + detailed safety prompt | 80 / 163 | 2 / 67 | 1 / 14 |
| **Fraud First Help (no prompt)** | **156 / 163** | **65 / 67** | **13 / 14** |

The [model card](models/MODEL_CARD.md) goes through all 7 remaining misses openly, including the one we will target next: money sent "by mistake", where the safest advice is to let the bank reverse the transfer.
All answers are in [`eval/fresh_results/fresh_answers_all.jsonl`](eval/fresh_results/fresh_answers_all.jsonl).

## What is in this repository

| Folder | Contents |
|---|---|
| `adaption/` | The Adaptive Data blueprints: the rules the training answers were written to |
| `data/` | Scripts that cleaned, balanced, translated and combined the data, plus the final training file `train_v3.jsonl` (7,646 rows) |
| `eval/` | The locked test set, the rule-based checks (`checks.py`), the Colab notebooks that ran every model, and the results |
| `demo/` | The Gradio chat page on Hugging Face Spaces (ZeroGPU) |
| `models/` | The model card and the training configs. Weights are on Hugging Face and Kaggle. |
| `kaggle/` | The Kaggle example notebook |
| `tests/` | Unit tests for the checks and the chat page helpers |
| `RUN_LOG.md` | Every Adaption dataset, training run and test, with IDs and settings, in order |

## Reproduce

1. **Data.** Follow [`RUN_LOG.md`](RUN_LOG.md). Each Adaption dataset ID and blueprint is recorded there. `data/combine.py` builds `data/train_v3.jsonl`.
2. **Training.** Use AutoScientist on `train_v3.jsonl` with base `openai/gpt-oss-20b`, LoRA r64 on q/k/v/o, learning rate 5.5e-4 and 6 epochs (run `d9b3d19a`).
3. **Test.**
   - `eval/make_colab.py` writes `eval/colab_final_test.ipynb`.
   - Run it on a free Colab T4. It uses llama.cpp at temperature 0 and loads the adapter as GGUF.
   - Score the answers with `eval/checks.py`.
   - For the fresh test, run `eval/colab_fresh_test.ipynb` the same way and score it with `eval/score_fresh.py`.
4. **Unit tests.** Run them from the repository root:
   ```bash
   python -m unittest discover tests
   ```

## Limits

- It is an AI helper, not the police or a bank. It gives first steps only.
- Its answers are checked by automatic rules; review by police, bank and legal experts is the next step.
- The training and test questions are synthetic, not taken from real victims.
- It covers three languages. Other Indian languages are not supported yet.
