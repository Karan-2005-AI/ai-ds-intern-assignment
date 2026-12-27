"""Interactive CLI: ask questions about the curriculum PDF, fully offline.

Usage:  python app.py            (start the model first: see start_server.ps1)
"""
import sys

from rag import Assistant, Config

PDF = "data/nitd_btech_aids_curriculum.pdf"


def main():
    cfg = Config()
    if "--v2" in sys.argv:
        cfg.prompt = "v2"
    if "--headers" in sys.argv:       # best measured configuration: course-aware chunks
        cfg.course_header = True
    print("Loading document and building index ...")
    bot = Assistant(PDF, cfg)
    print(f"Ready: {len(bot.pages)} pages, {len(bot.chunks)} chunks. Type 'exit' to quit.\n")
    while True:
        try:
            q = input("Question> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in {"exit", "quit", ""}:
            break
        a = bot.ask(q)
        print(f"\nAnswer ({a.seconds:.1f}s): {a.text}\n")
        print("Passages used (PDF page numbers):")
        for page, snip in a.sources:
            print(f"  - p.{page}: {snip}...")
        print()


if __name__ == "__main__":
    main()
