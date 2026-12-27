# Evaluation Summary (Pending Local Execution)

This file was prepared so your submission has the required `eval/summary.md` structure, **but no metrics are fabricated**: sandboxed execution has no internet access to download `data/document.pdf` and no local Ollama/Qwen2.5-1.5B runtime.

| Metric | before (`chunk_words=180`) | after (`chunk_words=100`) |
|---|---|---|
| Accuracy (all) | Pending local run | Pending local run |
| Accuracy (easy) | Pending local run | Pending local run |
| Accuracy (hard) | Pending local run | Pending local run |
| Accuracy (unanswerable) | Pending local run | Pending local run |
| Made something up | Pending local run | Pending local run |
| Wrong (not invented) | Pending local run | Pending local run |
| Refused although answer exists | Pending local run | Pending local run |
| Right page retrieved | Pending local run | Pending local run |
| Average response time (s) | Pending local run | Pending local run |
| Peak model memory (MB) | Pending local run | Pending local run |

## Exact commands to populate real numbers
```bash
python prepare.py
python evaluate.py data/document.pdf --label before --chunk-words 180
# Manually review eval/results_before.csv and set verdict to: correct | wrong | wrong_refusal | made_up
python evaluate.py data/document.pdf --label after --chunk-words 100
# Manually review eval/results_after.csv and set verdict to: correct | wrong | wrong_refusal | made_up
python evaluate.py --report
```
