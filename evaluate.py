"""Run the 25-question evaluation against the local assistant and write results.

Usage:
  python evaluate.py --name baseline --prompt v1 --chunk 1000 --top-k 3
  python evaluate.py --name run2     --prompt v2 --chunk 1000 --top-k 3

Metrics (all computed here, nothing hand-edited):
  accuracy            correct / 25 (keyword grading for answerable, refusal for not-in-doc)
  avg_response_s      mean wall-clock seconds per question (retrieval + generation)
  peak_rss_mb         peak resident memory of the llama-server process during the run
  hallucination_rate  share of answers that either (a) answer a not-in-document question
                      with content instead of refusing, or (b) contain a number / course code
                      that does not appear anywhere in the retrieved context.
  retrieval_hit       share of answerable questions whose gold page was in the retrieved chunks
"""
import argparse
import csv
import json
import re
import threading
import time

import psutil

from rag import Assistant, Config, NOT_FOUND

PDF = "data/nitd_btech_aids_curriculum.pdf"
REFUSAL = re.compile(r"does not contain|not (mentioned|provided|available|specified|found|present)|no information|cannot (find|answer)|not in the (document|context)", re.I)


def server_procs():
    return [p for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower().startswith("llama-server")]


class MemSampler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.peak = 0
        self.stop = False

    def run(self):
        while not self.stop:
            try:
                rss = sum(p.memory_info().rss for p in server_procs())
                self.peak = max(self.peak, rss)
            except psutil.Error:
                pass
            time.sleep(0.25)


CODE_OR_NUM = r"\b(?:adlb|adbb|adpb|phlb|hmlb|hspb|celb) ?\d{3}\b|\b\d{2,}\b"


def grade(row, answer):
    refused = bool(REFUSAL.search(answer))
    if row["difficulty"] == "not_in_doc":
        return refused, refused
    groups = [g for g in row["keywords"].split(";") if g]
    hits = sum(1 for g in groups if re.search(g, answer, re.I))
    return hits >= int(row["min_hits"]), refused


def unsupported_specifics(answer, context):
    """numbers / course codes in the answer that are absent from the retrieved context"""
    ctx = context.lower()
    found = set(re.findall(CODE_OR_NUM, answer.lower()))
    return sorted(t for t in found if t not in ctx and t.replace(" ", "") not in ctx.replace(" ", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--prompt", default="v1")
    ap.add_argument("--chunk", type=int, default=1000)
    ap.add_argument("--top-k", type=int, default=3)
    ap.add_argument("--course-header", action="store_true", help="prefix each chunk with its course title/code")
    args = ap.parse_args()

    cfg = Config(chunk_chars=args.chunk, top_k=args.top_k, prompt=args.prompt, course_header=args.course_header)
    bot = Assistant(PDF, cfg)
    rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8")))

    sampler = MemSampler()
    sampler.start()
    out, correct, halluc, hits_ret, ans_rows, times = [], 0, 0, 0, 0, []
    for r in rows:
        a = bot.ask(r["question"])
        ok, refused = grade(r, a.text)
        bad = [] if r["difficulty"] == "not_in_doc" else unsupported_specifics(a.text, a.context)
        h = (r["difficulty"] == "not_in_doc" and not refused) or bool(bad)
        pages = sorted({p for p, _ in a.sources})
        if r["difficulty"] != "not_in_doc":
            ans_rows += 1
            hits_ret += int(r["gold_page"]) in pages
        correct += ok
        halluc += h
        times.append(a.seconds)
        out.append({
            "id": r["id"], "difficulty": r["difficulty"], "question": r["question"],
            "reference_answer": r["reference_answer"], "model_answer": a.text.replace("\n", " "),
            "pages_retrieved": " ".join(map(str, pages)), "gold_page": r["gold_page"],
            "auto_correct": int(ok), "hallucinated": int(h), "unsupported_tokens": " ".join(bad),
            "seconds": round(a.seconds, 1), "prompt_tokens": a.prompt_tokens, "completion_tokens": a.completion_tokens,
        })
        print(f"{r['id']:>4} correct={int(ok)} halluc={int(h)} {a.seconds:5.1f}s | {a.text[:110]!r}", flush=True)
    sampler.stop = True

    summary = {
        "run": args.name, "model": "Qwen2.5-1.5B-Instruct Q4_K_M", "prompt": args.prompt,
        "chunk_chars": args.chunk, "top_k": args.top_k, "course_header": args.course_header, "n_questions": len(rows),
        "accuracy_all": round(correct / len(rows), 3),
        "accuracy_easy": round(sum(o["auto_correct"] for o in out if o["difficulty"] == "easy") / 10, 3),
        "accuracy_hard": round(sum(o["auto_correct"] for o in out if o["difficulty"] == "hard") / 10, 3),
        "correct_refusal_not_in_doc": round(sum(o["auto_correct"] for o in out if o["difficulty"] == "not_in_doc") / 5, 3),
        "avg_response_s": round(sum(times) / len(times), 1),
        "peak_rss_mb": round(sampler.peak / 1048576),
        "hallucination_rate": round(halluc / len(rows), 3),
        "retrieval_hit_rate": round(hits_ret / ans_rows, 3),
    }
    with open(f"eval/results_{args.name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    json.dump(summary, open(f"eval/summary_{args.name}.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
