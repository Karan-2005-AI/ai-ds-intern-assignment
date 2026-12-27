"""Retrieval-only check (no LLM needed): does the gold page appear in the top-k chunks?"""
import csv
import sys

from rag import Assistant, Config

rows = [r for r in csv.DictReader(open("eval/questions.csv", encoding="utf-8")) if r["gold_page"]]
for chunk, k, hdr in [(1000, 3, False), (1000, 5, False), (600, 5, False), (1500, 3, False), (1000, 3, True), (1000, 5, True)]:
    bot = Assistant("data/nitd_btech_aids_curriculum.pdf", Config(chunk_chars=chunk, top_k=k, course_header=hdr))
    miss = []
    for r in rows:
        pages = {c.page for c in bot.retrieve(r["question"])}
        if int(r["gold_page"]) not in pages:
            miss.append(r["id"])
    print(f"course_header={hdr} chunk={chunk} top_k={k} chunks={len(bot.chunks)} hit={len(rows)-len(miss)}/{len(rows)} missed={miss}")
