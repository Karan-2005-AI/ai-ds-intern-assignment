# On-device AI assistant for a university syllabus (AI & Data Science intern assignment)

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Runs offline](https://img.shields.io/badge/runs-100%25%20offline-brightgreen) ![Model](https://img.shields.io/badge/model-Qwen2.5--1.5B%20Q4-orange) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

**Contents:** [Run it](#run-it-in-under-10-minutes-windows-powershell) | [Results](#part-b---measurement-25-questions-evalquestionscsv) | [Failures](#three-worst-failures-and-what-i-would-fix-next) | [Limits](#honest-limits) | [Repo map](#repo-map) | [Universities](universities/README_scoring.md) | [Pitch script](docs/PITCH_SCRIPT.md)

A question-answering assistant that runs **fully on a laptop** (no cloud, no paid API) over one public 88-page document:
the **NIT Delhi B.Tech Artificial Intelligence & Data Science curriculum** (official, public).
Every answer shows the **page and passage** it came from.

* Model: **Qwen2.5-1.5B-Instruct**, 4-bit (Q4_K_M GGUF, 1.1 GB, 1.5 B parameters, Apache-2.0) run by **llama.cpp** (`llama-server`) on CPU.
* Retrieval: BM25 over page-aware chunks (`rank_bm25`).
* Tested on: Windows, 7.3 GB RAM, CPU only, no GPU.

## Run it in under 10 minutes (Windows PowerShell)
```powershell
git clone <this repo> ; cd <this repo>
pip install -r requirements.txt

# 1. inference engine (26 MB, CPU build) -> bin\
mkdir bin, models
curl.exe -L -o bin\llama.zip https://github.com/ggml-org/llama.cpp/releases/download/b13733/llama-b13733-bin-win-cpu-x64.zip
Expand-Archive bin\llama.zip bin

# 2. model (1.1 GB, one time) -> models\
curl.exe -L -o models\qwen2.5-1.5b-instruct-q4_k_m.gguf https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf

# 3. start the model server (leave this window open)
.\start_server.ps1

# 4. in a second window: ask questions
python app.py --headers          # best configuration (course-aware chunks)
```
`app.py` without `--headers` runs the plain baseline. The PDF is already in `data/`.
Example: `Question> Which clustering algorithms are listed in Module-IV of the Machine Learning syllabus?`
gives the answer plus `Passages used (PDF page numbers): p.63 ...`.

See real example answers with page citations in [`docs/SAMPLE_RUN.md`](docs/SAMPLE_RUN.md).

Page numbers are **PDF page numbers** (printed page number = PDF page - 1).

## Part B - measurement (25 questions, `eval/questions.csv`)
10 easy, 10 hard, 5 not in the document. Run: `python evaluate.py --name baseline`, then `python evaluate.py --name course_header --course-header`, then `python make_report.py`.

| Metric | Before (baseline) | After (one change: course title added to every chunk) |
|---|---|---|
| Accuracy (all 25) | 13/25 = 52% | **19/25 = 76%** |
| Easy (10) | 6/10 | 9/10 |
| Hard (10) | 3/10 | 6/10 |
| Not-in-doc refused correctly (5) | 4/5 | 4/5 |
| Avg response time | 13.9 s | 12.1 s |
| Peak memory (llama-server process) | 1902 MB | 1663 MB |
| Made-something-up rate | 2/25 = 8% | 2/25 = 8% |
| Right page found by retrieval (20 answerable) | 70% | 95% |

Full per-question answers and scores: `eval/evaluation_sheet.csv` (before and after side by side).

**The one change.** Syllabus pages do not repeat the course name (it is printed on an earlier page), so BM25 could not tell "Machine Learning" lessons from "Deep Learning" lessons. I prefixed each chunk with `[Course: <title> (<code>)]`. Nothing else changed (same model, chunk size 1000, top-3, same prompt).

**How things are measured.**
* *Accuracy*: automatic keyword grading per question (`keywords`, `min_hits` in the CSV); a not-in-document question counts as correct only if the model refuses.
* *Made something up*: a not-in-document question answered with content, **or** an answer containing a number / course code that is not in the retrieved text. This is a proxy and can miss wrong answers that use words only.
* *Memory*: peak RSS of the `llama-server` process sampled every 0.25 s (Python adds ~100 MB).
* *Time*: wall-clock per question, retrieval + generation, CPU only.

### Three worst failures and what I would fix next
1. **N3 (made up an answer).** Asked for the Cyber Security syllabus, which is *only listed* in the semester table, the model described IoT topics as if they were Cyber Security. Retrieval returned an unrelated syllabus page and the 1.5 B model did not notice. *Fix:* the stricter prompt `v2` already in `rag.py` (not yet tested), plus a retrieval-score threshold so weak matches become "not in document".
2. **H1 (wrong list, invented course).** "Which first-semester courses carry 4 credits?" The semester table is split over pages 7-8 and the right page was not retrieved; the model listed 7th/8th-semester courses and an invented code (`ADLB 452`). *Fix:* table-aware chunking (one chunk per semester table) and re-ranking.
3. **H6 / E7 (confident wrong number).** "Which AI lab experiment uses Q-Learning?" answered "10" (correct: 9); "Which semester is Operating Systems in?" answered "4th" (correct: 3rd). The right page was retrieved, but a 1.5 B model reads the wrong row of a table flattened to plain text. *Fix:* keep table rows as separate lines, and try a 3 B model (Qwen2.5-3B is still under 4 B).

Also seen: answers that were only a citation (`[Page 11]`, `Module-IV`) without content (H5, H8) - a prompt/format problem, same fix as #1.

## Honest limits
* The questions were drafted by an AI assistant while reading the PDF, and **the course-header idea came after I saw retrieval misses on these same 25 questions**, so the "after" number is optimistic for unseen questions.
* Keyword grading can mark a correct answer wrong (and the reverse); every answer is in the sheet so a human can re-grade.
* One run per configuration (temperature 0, so deterministic, but not repeated).

## Repo map
| Path | What |
|---|---|
| `rag.py`, `app.py` | the assistant and its command-line app |
| `start_server.ps1` | starts the local model |
| `evaluate.py`, `make_report.py`, `eval/` | questions, raw results per run, evaluation sheet, before/after table, retrieval check |
| `universities/` | Part C: scored list of private universities (`README_scoring.md` explains it) |
| `docs/PITCH_SCRIPT.md` | Part D: 3-minute demo + pitch script |
| `docs/NOTE_one_page.md` | tools used, time spent, week-one plan |
| `tools_download_model.py` | helper I used because my internet was slow (not needed for you) |

## Source and licences
Document: NIT Delhi, "Course Curriculum for B.Tech in AI and Data Science 2023-24 onwards" (public PDF, https://old.nitdelhi.ac.in/wp-content/uploads/2025/08/B.-Tech-AI-DS_-Course-Curriculum_as-per-NBA.pdf).
Model: Qwen2.5-1.5B-Instruct (Apache-2.0). Engine: llama.cpp (MIT).
