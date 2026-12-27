# Evaluation protocol (25 questions)

The starter question bank contains 10 easy, 10 hard and 5 unanswerable questions. It is a **draft benchmark**, not evidence that the selected PDF contains every answer. Before running the official evaluation, open `data/document.pdf`, verify every answerable question against it, replace any unsupported question, enter the correct PDF page in `gold_page`, and adjust `expected` to concise facts that must appear in a correct answer. Keep the five unanswerable questions genuinely absent from the selected document. Do not change the test set between the before and after runs.

## Baseline and one-change experiment

1. Install Ollama and pull `qwen2.5:1.5b`.
2. Put the chosen public syllabus PDF at `data/document.pdf` and confirm it has at least 40 pages.
3. Run `python evaluate.py data/document.pdf --label before --chunk-words 180`.
4. Inspect **all 25** answers in `eval/results_before.csv`. Set each `verdict` to `correct`, `wrong_refusal`, `wrong`, or `made_up`. A correct answer must be supported by the cited passages and have the right page.
5. Run again changing only chunk size: `python evaluate.py data/document.pdf --label after --chunk-words 100`.
6. Inspect and manually correct `eval/results_after.csv` using the same rules.
7. Run `python evaluate.py --report`.

`wrong` means an answer is incorrect but not clearly fabricated; `made_up` means it states unsupported information; `wrong_refusal` means it refuses despite evidence being present. For unanswerable questions, a refusal is correct and any substantive answer is a made-up answer.

## What to report

Report overall accuracy and separate easy/hard/unanswerable accuracy, average response time, peak model/process memory, and the number of made-up answers. Include the hardware (CPU, RAM, OS), model name/size, PDF title/page count, and exact commands. The script's automatic verdict is only a first-pass hint: manual review is required. Do not present blank or unverified results as measured results.
