# One-page note: tools, time, week one

**Name / City:** <your full name>, <your city>   **Role:** AI and Data Science Intern

## Tools used and where (AI tools are allowed - disclosed honestly)
| Tool | Where it was used |
|---|---|
| **Bob (IBM AI coding assistant)** | Wrote the first version of the code (`rag.py`, `app.py`, `evaluate.py`, scoring scripts), drafted the 25 test questions from the PDF, found the public data sources, drafted the README and pitch script. I reviewed the output and can explain it on a live call. |
| llama.cpp (`llama-server`) | Runs the model on the CPU |
| Qwen2.5-1.5B-Instruct Q4_K_M | The on-device language model (1.5 B parameters) |
| rank_bm25, pypdf, requests, psutil | Retrieval, PDF reading, API calls, memory measurement |
| NIRF India Rankings 2025 (public) | Data for the university scoring sheet |

## Time spent
About 2 hours of machine time, of which roughly 1 hour was waiting for a slow internet download of the 1.1 GB model. (Edit this to the real time you spent reviewing and recording.)

## What I would build in week one with you
1. **Day 1-2:** point the assistant at one real university document set (syllabus, regulations, circulars) and add a "not in the document" safety net: a retrieval-score threshold and a stricter prompt. Target: made-up answers from 8% to under 2% on a 100-question test.
2. **Day 3:** table-aware chunking and a 3 B model; re-run the same evaluation and publish before/after.
3. **Day 4:** package it as a one-click Windows installer so a registrar's office can run it without a terminal.
4. **Day 5:** add the missing feature in the university sheet - "offers B.Tech AI & DS" checked from each website - and re-fit the scoring weights on Coding Pro's real conversations; give the sales team a ranked call list.
