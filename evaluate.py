"""Run the 25 test questions and write answers, scores and metrics.

    python evaluate.py data/document.pdf --label before
    python evaluate.py data/document.pdf --label after --chunk-words 100   # change ONE thing
    python evaluate.py --report                                            # after checking by hand

Only clear refusals are scored automatically. Open eval/results_<label>.csv, read every answer,
and set the `verdict` column (correct / wrong / wrong_refusal / made_up) before --report.
"""
import argparse, csv, glob, json, os, re, sys

from assistant import REFUSAL, add_model_args, build


VERDICTS = ("correct", "wrong", "wrong_refusal", "made_up")


def verdict(row, answer):
    """Decide only the clear cases. Keywords cannot tell a right answer from a wrong one
    ("both use labelled data" contains the keyword), so every other answer is left to you."""
    refused = answer.strip().lower().rstrip(".") == REFUSAL.lower().rstrip(".")
    if row["type"] == "unanswerable":
        return "correct" if refused else "review"
    return "wrong_refusal" if refused else "review"


def summarise(rows):
    n = len(rows)
    count = lambda v, t=None: sum(r["verdict"] == v and (t is None or r["type"] == t) for r in rows)
    size = lambda t: sum(r["type"] == t for r in rows)
    out = {"Accuracy (all)": f"{count('correct')}/{n}"}
    for t in ("easy", "hard", "unanswerable"):
        out[f"Accuracy ({t})"] = f"{count('correct', t)}/{size(t)}"
    out["Made something up"] = f"{count('made_up')}/{n}"
    out["Wrong (not invented)"] = f"{count('wrong')}/{n}"
    out["Refused although answer exists"] = f"{count('wrong_refusal')}/{n}"
    pages = [r for r in rows if r["type"] != "unanswerable" and r["gold_page"]]
    out["Right page retrieved"] = f"{sum(bool(set(r['gold_page'].split()) & set(r['pages'].split())) for r in pages)}/{len(pages)}"
    out["Average response time (s)"] = f"{sum(float(r['seconds']) for r in rows) / n:.2f}"
    mem = [float(r["memory_mb"]) for r in rows if r["memory_mb"]]
    out["Peak model memory (MB)"] = f"{max(mem):.0f}" if mem else "not reported"
    return out


def report():
    order = {"before": 0, "after": 1}
    files = sorted(glob.glob("eval/results_*.csv"),
                   key=lambda f: (order.get(os.path.basename(f)[8:-4], 2), f))
    if not files:
        sys.exit("No results yet.")
    names = [os.path.basename(f)[8:-4] for f in files]
    tables = [list(csv.DictReader(open(f, encoding="utf-8-sig"))) for f in files]
    for f, rows in zip(files, tables):
        todo = [r["id"] for r in rows if r["verdict"].strip() not in VERDICTS]
        if todo:
            sys.exit(f"{f}: set the verdict for {', '.join(todo)} to one of {', '.join(VERDICTS)}, "
                     "then run: python evaluate.py --report")
        for r in rows:
            r["verdict"] = r["verdict"].strip()
    stats = [summarise(rows) for rows in tables]
    lines = ["| Metric | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    lines += [f"| {k} | " + " | ".join(s[k] for s in stats) + " |" for k in stats[0]]
    open("eval/summary.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    if "--report" in sys.argv:
        return report()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_model_args(p)
    p.add_argument("--label", required=True)
    p.add_argument("--questions", default="eval/questions.csv")
    a = p.parse_args()
    questions = list(csv.DictReader(open(a.questions, encoding="utf-8")))
    missing = [q["id"] for q in questions if q["type"] != "unanswerable" and not q["gold_page"].strip()]
    if missing:
        print(f"Warning: no gold_page for {', '.join(missing)}. Check these questions against your PDF first.")
    bot = build(a)
    bot.ask("warm up")  # model load time is not counted
    rows = []
    for q in questions:
        r = bot.ask(q["question"])
        mem = bot.llm.memory_mb()
        rows.append(dict(q, answer=r["answer"], pages=" ".join(str(h["page"]) for h in r["passages"]),
                         seconds=f"{r['seconds']:.2f}", memory_mb=f"{mem:.0f}" if mem else "",
                         verdict=verdict(q, r["answer"])))
        print(q["id"], rows[-1]["verdict"], f"{r['seconds']:.1f}s")
    out = f"eval/results_{a.label}.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    json.dump({k: v for k, v in vars(a).items()}, open(f"eval/config_{a.label}.json", "w"), indent=2)
    print(f"Wrote {out}. Read each answer, set every 'review' verdict, then run: python evaluate.py --report")


if __name__ == "__main__":
    main()
