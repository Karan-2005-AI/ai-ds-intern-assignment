"""Resume-and-parallelise download of the GGUF model from several public mirrors.

Only used because the local internet link is slow; the README tells users to simply download the file once.
"""
import os
import subprocess
import sys
import threading
import time
import queue

import requests

NAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
SOURCES = [
    f"https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/{NAME}",
    f"https://modelscope.cn/models/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/master/{NAME}",
    f"https://hf-mirror.com/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/{NAME}",
]
WEIGHT = [1, 2, 1]          # workers per source
BLOCK = 16 * 1024 * 1024
OUT = f"models/{NAME}"
PARTS = "models/parts"

head = requests.head(SOURCES[0], allow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
TOTAL = int(head.headers["Content-Length"])
start = os.path.getsize(OUT) if os.path.exists(OUT) else 0
start -= start % BLOCK            # re-download the last partial block of the prefix
os.makedirs(PARTS, exist_ok=True)
print("total", TOTAL, "prefix", start, flush=True)

blocks = queue.Queue()
for s in range(start, TOTAL, BLOCK):
    if not os.path.exists(f"{PARTS}/{s}.done"):
        blocks.put(s)


def worker(url):
    while True:
        try:
            s = blocks.get_nowait()
        except queue.Empty:
            return
        e = min(s + BLOCK, TOTAL) - 1
        try:
            tmp = f"{PARTS}/{s}.tmp"
            subprocess.run(["curl.exe", "-L", "-s", "-f", "--retry", "3", "--max-time", "900", "-r", f"{s}-{e}", "-o", tmp, url], check=True)
            if os.path.getsize(tmp) != e - s + 1:
                raise RuntimeError(f"bad size {os.path.getsize(tmp)}")
            os.replace(tmp, f"{PARTS}/{s}.bin")
            open(f"{PARTS}/{s}.done", "w").close()
            print("ok", s // BLOCK, url.split("/")[2], flush=True)
        except Exception as ex:                      # put it back and retry elsewhere
            print("retry", s // BLOCK, url.split("/")[2], str(ex)[:60], flush=True)
            blocks.put(s)


threads = [threading.Thread(target=worker, args=(u,)) for u, w in zip(SOURCES, WEIGHT) for _ in range(w)]
[t.start() for t in threads]
[t.join() for t in threads]

with open(OUT, "r+b" if os.path.exists(OUT) else "wb") as f:
    f.truncate(start)
    f.seek(start)
    for s in range(start, TOTAL, BLOCK):
        f.write(open(f"{PARTS}/{s}.bin", "rb").read())
print("assembled", os.path.getsize(OUT), "expected", TOTAL)
sys.exit(0 if os.path.getsize(OUT) == TOTAL else 1)
