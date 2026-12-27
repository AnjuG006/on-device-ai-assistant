# Campus Document Assistant (local/on-device AI)

A local PDF question-answering prototype. It retrieves passages from a public syllabus and displays the page used for each response. The default model is Qwen2.5-1.5B through Ollama (1.5 billion parameters); the app does not call a paid API or hosted model.

## 1. Requirements

- Python 3.10+
- Ollama installed locally: https://ollama.com/download
- A public, text-based syllabus PDF with at least 40 pages
- Enough RAM for the model and runtime

## 2. Source PDF

Chaitanya Bharathi Institute of Technology, B.E. Artificial Intelligence and Data Science syllabus (R22):
https://www.cbit.ac.in/wp-content/uploads/2026/11/AIDS_R22-Syllabus_13-11-2026.pdf

The PDF is not inside this ZIP. `run.bat` / `run.sh` download it to `data/document.pdf` on first run (or run `python prepare.py`). If that fails, save it there from a browser.

`prepare.py` also fills `gold_page` in `eval/questions.csv`. The questions were written from a web text extract of the syllabus, so check each answer and page against the PDF before testing.

## 3. Install and run

Quickest way: run `run.bat` (Windows) or `sh run.sh` (macOS/Linux).

Or step by step:

```bash
ollama pull qwen2.5:1.5b
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python assistant.py data/document.pdf
```

After the model and PDF are downloaded, inference runs locally.

## 4. Evaluation (Part B)

The draft benchmark is `eval/questions.csv` (10 easy, 10 hard, 5 unanswerable). First verify that every answerable question is answered by the selected PDF; enter the exact PDF page and evidence-based expected facts. Replace unsupported questions. Follow `docs/EVALUATION_GUIDE.md`.

```bash
python evaluate.py data/document.pdf --label before --chunk-words 180
# Set every 'review' verdict in eval/results_before.csv
python evaluate.py data/document.pdf --label after --chunk-words 100
# Set every 'review' verdict in eval/results_after.csv
python evaluate.py --report
```

Only chunk size changes between the two runs. The script scores only clear refusals; you judge every other answer and its cited page. Actual result CSVs and summary are generated only after running the model on your laptop.

## 5. Part C

See `universities/NOTES.md`, `universities/data.csv` and `universities/university_scores.xlsx`. The scoring is a screening heuristic, not an independently validated ranking. Verify every input against current public sources before presenting the list as fact.

## 6. Part D

Use `docs/PITCH.md` and `docs/DEMO_CHECKLIST.md` to record a real three-minute demo. Replace all bracketed evaluation placeholders with the actual manually checked results.

## Submission checklist

- [ ] `data/document.pdf` is included and has 40+ pages.
- [ ] All 25 questions have been checked against that PDF; `gold_page` is filled for answerable questions.
- [ ] Before and after results CSVs (`eval/results_before.csv`, `eval/results_after.csv`) are included as templates — **must be populated and manually reviewed locally**.
- [ ] `eval/summary.md` scaffolded — **replace pending rows after running `evaluate.py --report` locally**.
- [ ] Three actual failures and proposed fixes are documented.
- [x] `universities/university_scores.xlsx` rebuilt and verified via `universities/score.py` (25 ranked private/deemed candidates from 34 total).
- [ ] `docs/NOTE.md` has real tools/time/hardware/results.
- [ ] A real three-minute demo video is recorded and linked or included.
- [ ] Repository is public and README setup works on a clean laptop.

## Limitations

Text PDFs only; scanned pages and complex tables may extract poorly. PDF page numbers are physical PDF page numbers. Local inference does not by itself provide authentication, encryption, or access control.
