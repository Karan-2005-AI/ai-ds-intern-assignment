"""Build the final evaluation sheet + before/after table from the saved run results.

Re-applies the (fixed) hallucination rule to the saved CSVs so both runs are scored identically:
  hallucinated = (not-in-doc question answered with content) OR (answer has a number / course code absent from the context)
"""
import csv
import json
import re

CODE_OR_NUM = re.compile(r"^(?:adlb|adbb|adpb|phlb|hmlb|hspb|celb) ?\d{3}$|^\d{2,}$")
RUNS = [("baseline", "Before (baseline)"), ("course_header", "After (course header)")]


def load(name):
    rows = list(csv.DictReader(open(f"eval/results_{name}.csv", encoding="utf-8")))
    for r in rows:
        toks = [t for t in re.findall(r"[a-z]+ \d+|\S+", r["unsupported_tokens"]) if CODE_OR_NUM.match(t)]
        refused_wrong = r["difficulty"] == "not_in_doc" and r["auto_correct"] == "0"
        r["hallucinated"] = int(refused_wrong or bool(toks))
    return rows, json.load(open(f"eval/summary_{name}.json"))


def stats(rows, s):
    n = len(rows)
    acc = lambda d: sum(int(r["auto_correct"]) for r in rows if r["difficulty"] == d)
    return {
        "Accuracy (all 25)": f"{sum(int(r['auto_correct']) for r in rows)}/{n} = {sum(int(r['auto_correct']) for r in rows)/n:.0%}",
        "Easy (10)": f"{acc('easy')}/10",
        "Hard (10)": f"{acc('hard')}/10",
        "Not-in-doc refused correctly (5)": f"{acc('not_in_doc')}/5",
        "Avg response time": f"{s['avg_response_s']} s",
        "Peak memory (llama-server)": f"{s['peak_rss_mb']} MB",
        "Made-something-up rate": f"{sum(r['hallucinated'] for r in rows)}/{n} = {sum(r['hallucinated'] for r in rows)/n:.0%}",
        "Gold page retrieved (answerable 20)": f"{s['retrieval_hit_rate']:.0%}",
    }


data = {k: load(k) for k, _ in RUNS}
tables = {k: stats(*data[k]) for k, _ in RUNS}
lines = ["| Metric | " + " | ".join(l for _, l in RUNS) + " |", "|---|---|---|"]
for m in tables["baseline"]:
    lines.append(f"| {m} | " + " | ".join(tables[k][m] for k, _ in RUNS) + " |")
open("eval/before_after.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))

# evaluation sheet: both runs side by side for every question (manual_correct filled in by hand later)
b, a = data["baseline"][0], data["course_header"][0]
with open("eval/evaluation_sheet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "difficulty", "question", "reference_answer", "gold_page",
                "before_answer", "before_pages_retrieved", "before_correct", "before_made_up", "before_seconds",
                "after_answer", "after_pages_retrieved", "after_correct", "after_made_up", "after_seconds"])
    for x, y in zip(b, a):
        w.writerow([x["id"], x["difficulty"], x["question"], x["reference_answer"], x["gold_page"],
                    x["model_answer"], x["pages_retrieved"], x["auto_correct"], x["hallucinated"], x["seconds"],
                    y["model_answer"], y["pages_retrieved"], y["auto_correct"], y["hallucinated"], y["seconds"]])
