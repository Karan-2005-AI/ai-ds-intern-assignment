"""On-device question answering over one public PDF.

Everything runs locally:
  * retrieval  : BM25 (rank_bm25) over page-aware chunks
  * generation : a <4B open model (Qwen2.5-1.5B-Instruct, Q4_K_M GGUF) served by
                 llama.cpp's `llama-server` on localhost. No cloud, no paid API.
"""
import re
import time
from dataclasses import dataclass, field

import requests
from pypdf import PdfReader
from rank_bm25 import BM25Okapi

SERVER_URL = "http://127.0.0.1:8080/v1/chat/completions"
NOT_FOUND = "The document does not contain this information."

PROMPTS = {
    # v1: plain instruction + refusal rule
    "v1": (
        "You answer questions about a university curriculum document. "
        "Use the context below. If the answer is not in the context, reply exactly: "
        f"\"{NOT_FOUND}\" "
        "Cite the page you used like [Page N]."
    ),
    # v2: stricter - quote-first, never use outside knowledge, short answers
    "v2": (
        "You are a careful assistant for ONE document: the NIT Delhi B.Tech AI & Data Science curriculum.\n"
        "Rules:\n"
        "1. Use ONLY facts written in the context. Never use outside knowledge.\n"
        "2. Keep the answer short (1-3 sentences or a short list) and copy names, numbers and course codes exactly.\n"
        "3. End with the page(s) you used, like [Page N].\n"
        "4. If the context does not clearly contain the answer (for example fees, placements, admissions, "
        "faculty names, or a course whose syllabus is not shown), reply exactly: "
        f"\"{NOT_FOUND}\""
    ),
}

STOP = set("the a an of and or to in on for is are was were be by with as at from that this it its what which who how many much do does did".split())


def tokenize(text: str):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


@dataclass
class Chunk:
    page: int          # 1-based PDF page index
    text: str


@dataclass
class Config:
    chunk_chars: int = 1000
    overlap_chars: int = 150
    top_k: int = 3
    prompt: str = "v1"
    max_tokens: int = 220
    course_header: bool = False   # prefix every chunk with the course it belongs to


@dataclass
class Answer:
    text: str
    sources: list = field(default_factory=list)   # [(page, snippet)]
    seconds: float = 0.0
    context: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0


def load_pages(pdf_path: str):
    return [(p.extract_text() or "") for p in PdfReader(pdf_path).pages]


def course_per_page(pages):
    """Syllabus pages usually do not repeat the course name, so carry the last
    'Course Title ... / Course Code ...' seen on an earlier page forward."""
    cur, out = "", []
    for text in pages:
        t = re.search(r"Course Title\s+([^\n]+)", text)
        c = re.search(r"Course Code\s+([A-Z]{2,4}\s?\d{3})", text)
        if t and c:
            cur = f"{t.group(1).strip()} ({c.group(1).strip()})"
        out.append(cur)
    return out


def make_chunks(pages, chunk_chars, overlap_chars, course_header=False):
    chunks = []
    courses = course_per_page(pages)
    for pno, text in enumerate(pages, 1):
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n\s*\n+", "\n", text).strip()
        if not text:
            continue
        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_chars)
            if end < len(text):                       # prefer to cut at a line end
                cut = text.rfind("\n", start + chunk_chars // 2, end)
                end = cut if cut != -1 else end
            piece = text[start:end].strip()
            if piece and course_header and courses[pno - 1]:
                piece = f"[Course: {courses[pno - 1]}]\n{piece}"
            if piece:
                chunks.append(Chunk(pno, piece))
            if end >= len(text):
                break
            start = max(end - overlap_chars, start + 1)
    return chunks


class Assistant:
    def __init__(self, pdf_path: str, cfg: Config = None):
        self.cfg = cfg or Config()
        self.pages = load_pages(pdf_path)
        self.chunks = make_chunks(self.pages, self.cfg.chunk_chars, self.cfg.overlap_chars, self.cfg.course_header)
        self.bm25 = BM25Okapi([tokenize(c.text) for c in self.chunks])

    def retrieve(self, question: str):
        scores = self.bm25.get_scores(tokenize(question))
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [self.chunks[i] for i in order[: self.cfg.top_k]]

    def ask(self, question: str) -> Answer:
        t0 = time.perf_counter()
        hits = self.retrieve(question)
        context = "\n\n".join(f"[Page {c.page}]\n{c.text}" for c in hits)
        msgs = [
            {"role": "system", "content": PROMPTS[self.cfg.prompt]},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]
        r = requests.post(
            SERVER_URL,
            json={"messages": msgs, "temperature": 0, "max_tokens": self.cfg.max_tokens},
            timeout=600,
        )
        r.raise_for_status()
        j = r.json()
        text = j["choices"][0]["message"]["content"].strip()
        usage = j.get("usage", {})
        return Answer(
            text=text,
            sources=[(c.page, c.text[:200].replace("\n", " ")) for c in hits],
            seconds=time.perf_counter() - t0,
            context=context,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
        )
