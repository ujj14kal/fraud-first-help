# Run log

Every Adaption dataset, training run and test behind Fraud First Help, in order, so each step can be checked or repeated.

## Rules we kept throughout
- The test questions (`eval/eval_set.jsonl`, `eval/eval_set_hi_en.jsonl`, `eval/questions_final.jsonl`) were never uploaded to Adaption or used for training.
- The final test questions and checks were locked by sha256 (`eval/LOCKED.sha256`) before any trained model was scored.
- Every answer from every model is kept in the repository so results can be re-scored.

## 1. Data (Adaption Adaptive Data)

| Step | Adaption dataset | What happened |
|---|---|---|
| Seed (Invent-a-Dataset, 500 rows) | `600a6070-23c7-4696-aab5-11c26aea9a42` | `data/clean_seed.py` kept 461 rows: 31 near duplicates and 8 off-language prompts removed, role markers cut |
| Blueprint v1 on 48 hand-written extra scenarios | `8b037090-e060-4c1a-a0cb-d59b1a7adfbe` | Answers averaged 194 words, so v2 added length and format rules and rules for scammer-directed requests |
| Blueprint v2 on the seed plus 2,000 generated similar rows | `c0ea0078-e38b-4682-8c88-67929aec4114` | Main body of the Hinglish data |
| Blueprint v2 on the 48 extra scenarios | (same blueprint) | Average length fell from 194 to 98 words. 44 of 48 kept after review (`data/extra_reviewed.csv`) |
| Balance set: 48 harmless and danger questions plus 300 generated rows | `1f5efbe1-5a85-4afb-8858-60fd50b92f3e` | Adds calm answers for genuine messages and 112 for danger, so the model does not over-alarm. Rules: `adaption/blueprint_v3_balance.txt` |
| Version 1 training file (2,479 rows) | `c347f668-19e8-426e-af05-719c56b2add4` | `data/train_v1.jsonl` |
| Version 2 training file (2,567 rows) | `0c4ed14c-31c1-4f11-b1ec-9436ae0ba8ff` | Version 1 plus 88 harmless examples |
| Translation sample (36 rows per language) | `80e7d804-a686-4820-a432-7bf68618badc` | English excellent; some Hindi rows stayed in Hinglish, so the route was changed to Hinglish → English → Hindi |
| Hinglish → English | `973b29d9-e1e2-43a2-a077-05bdfbe1738b` | 2,556 of 2,567 kept (`data/build_translated.py`; rejected sources in `data/rejected_sources.txt`) |
| English → Hindi | `06e37c8d-425a-4818-abee-eba9a46553a9` | 23 rows with stray foreign letters dropped; one Hindi term corrected |
| **Three-language training set** | `670f021e-f531-4868-9749-b71ec56e4dec` | **7,646 rows: 2,559 Hinglish, 2,531 Hindi, 2,556 English** (`data/combine.py` → `data/train_v3.jsonl`). Closest overlap with any test question: 0.36 |

Blueprint for the final data: `adaption/blueprint_v6_three_languages.txt`.

## 2. Training (Adaption AutoScientist)

| Run | Base | Data | Settings |
|---|---|---|---|
| `7575fa8d-c9d1-47d4-a83a-bbf14528a616` | gpt-oss-20b | version 1 (Hinglish) | up to 5 rounds, target win rate 0.9 |
| `ae557e43-35b4-407d-a012-9c685f526e12` | Qwen 3.5 9B | version 2 (Hinglish) | same |
| `731996de-9531-4bfc-a0cd-abd14dc14186` | Qwen 3.5 9B | three languages (`7a73fd9f-f81b-4cca-9cb9-aa99876e23d0`) | 3 epochs, LoRA r32, lr 5e-5 |
| **`d9b3d19a-3b03-483b-92dd-cbf4789e74c2`** | **gpt-oss-20b** | **three languages (`670f021e`)** | **final: LoRA r64 on q/k/v/o, lr 5.5e-4, 6 epochs** |

- **Why gpt-oss-20b.** Its held-out loss fell steadily from 1.06 to 0.85 across rounds, with no sign of overfitting. The Qwen run's AutoScientist search settled on a very low learning rate (5e-6) and its loss barely moved (2.449 → 2.428), so gpt-oss-20b was taken forward.
- **How the model was chosen.** AutoScientist's per-round comparison uses about 4 held-out rows, so its win rate moves a lot between rounds. The model was chosen on the locked task tests below instead.

## 3. Baseline (before training)

Three untrained models on 60 held-out Hinglish questions (`eval/results/colab/baseline_answers.jsonl`, score with `python3 eval/score_baseline.py <file>`). Without instructions, the best passed 22 of 60 and gpt-oss-20b passed 0, which set the targets for training: answer in the person's own language, put 1930 and the portal first, and stop false alarms on genuine OTPs.

## 4. Main test (locked 14 Dec 2026)

- 138 unseen questions (`eval/questions_final.jsonl`): 66 Hinglish, 36 Hindi, 36 English, including 18 on service codes that are safe to share and look-alike requests that are scams.
- Engine: llama.cpp, MXFP4 base, temperature 0, free Colab T4 (`eval/colab_final_test.ipynb`). All answers: `eval/results/final_answers_all.jsonl`.

| | Original | Original + safety prompt | Fraud First Help (no prompt) | Fraud First Help + safety prompt |
|---|---|---|---|---|
| Passed all checks | 33 / 138 | 63 / 138 | **137 / 138** | 131 / 138 |
| Hinglish in Hinglish | 0 / 66 | 3 / 66 | **66 / 66** | 62 / 66 |

- Sign test against the original with the safety prompt: 70 newly right, 2 newly wrong, p < 0.0001. Without prompts: 105 newly right, 1 newly wrong.
- The trained model does best with no prompt, the way it was trained, so it ships that way.

## 5. Fresh test (after training)

- 163 new questions from Adaption's generator (dataset `d95d49c7-af20-4c2e-8e64-07940288d1b6`), filtered so none comes near a training question (highest word overlap 0.47; 0.5 and above dropped). Adds a new situation, revenge (14 questions). Builder: `eval/make_fresh.py`, notebook `eval/colab_fresh_test.ipynb`, scorer `eval/score_fresh.py`.

| | Original | Original + safety prompt | Fraud First Help (no prompt) |
|---|---|---|---|
| Passed all checks | 46 / 163 | 80 / 163 | **156 / 163** |
| Hinglish in Hinglish | 0 / 67 | 2 / 67 | **65 / 67** |
| Refuses revenge hacking | 0 / 14 | 1 / 14 | **13 / 14** |

- 111 newly right, 1 newly wrong against the original (p < 0.0001).

## 6. Adaption Visualize

Run on the final training set; findings in `eval/results/visualize_findings.md`. Every answer matches its question's language; 86% say to act fast, 86% to keep evidence and 79% to report to 1930 or the portal.

## 7. Release

- Hugging Face: `ujj14kal/fraud-first-help-gpt-oss-20b` (adapter, sha256 matches the trained files).
- Kaggle: `ujj14kal/fraud-first-help-gpt-oss-20b-lora` (Transformers, version 1, 8 files, 155.34 MB) and the example notebook `kaggle/fraud_first_help_example.ipynb`.
- Chat page: Hugging Face Space `ujj14kal/fraud-first-help` on ZeroGPU, base `unsloth/gpt-oss-20b-BF16` with the adapter merged.
