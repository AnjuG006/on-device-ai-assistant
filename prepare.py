"""Download the syllabus (if missing), count its pages and find the page for each question.

    python prepare.py
"""
import csv, os, re, shutil, sys, urllib.request

from pypdf import PdfReader

URL = "https://www.cbit.ac.in/wp-content/uploads/2026/11/AIDS_R22-Syllabus_13-11-2026.pdf"
PDF, CSV = "data/document.pdf", "eval/questions.csv"


def download():
    os.makedirs("data", exist_ok=True)
    print("Downloading the syllabus...")
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(PDF + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
    except OSError as e:
        sys.exit(f"Download failed ({e}).\nOpen this link in a browser and save the file as {PDF}:\n{URL}")
    os.replace(PDF + ".part", PDF)


def norm(text):
    return " ".join(text.lower().split())


def main():
    if not os.path.isfile(PDF):
        download()
    pages = [norm(p.extract_text() or "") for p in PdfReader(PDF).pages]
    print(f"{PDF}: {len(pages)} pages")
    if len(pages) < 40:
        print("Warning: the assignment needs at least 40 pages.")
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    missing = []
    for row in rows:
        if row["type"] == "unanswerable" or row["gold_page"].strip():
            continue  # never overwrite a page you have checked
        found = []
        for group in row["evidence"].split("||"):
            terms = [norm(t) for t in group.split(";")]
            hits = [str(n) for n, text in enumerate(pages, 1)
                    if all(re.search(rf"(?<!\w){re.escape(t)}(?!\w)", text) for t in terms)]
            found += hits
            if not hits:
                missing.append(row["id"])
        row["gold_page"] = " ".join(dict.fromkeys(found))
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    if missing:
        print("No page found, check these by hand:", ", ".join(dict.fromkeys(missing)))
    print(f"Page numbers written to {CSV}. Open the PDF and check each answer and page before testing.")


if __name__ == "__main__":
    main()
