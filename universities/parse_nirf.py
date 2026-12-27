"""Parse the official NIRF India Rankings 2025 (University category) page into a CSV.

Source page (public): https://www.nirfindia.org/Rankings/2025/UniversityRanking.html
Gives institute id, name, city, state, overall score, rank and the five NIRF sub-scores
(TLR, RPC, GO, OI, Perception) for the top 100 universities.
"""
import csv
import re

html = open("data/nirf_university_2025.html", encoding="utf-8").read()
text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", html))
pat = re.compile(
    r"(IR-O-U-\d+)\|+([^|]+?)\|+More Details.*?TLR \(100\)\|+RPC \(100\)\|+GO \(100\)\|+OI \(100\)\|+PERCEPTION \(100\)"
    r"\|+([\d.]+)\|+([\d.]+)\|+([\d.]+)\|+([\d.]+)\|+([\d.]+)\|+([^|]+?)\|+([^|]+?)\|+([\d.]+)\|+(\d+)\|"
)
rows = [m.groups() for m in pat.finditer(text)]
with open("universities/nirf2025_university_top100.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["nirf_id", "name", "tlr", "rpc", "go", "oi", "perception", "city", "state", "nirf_score", "nirf_rank"])
    w.writerows(rows)
print(len(rows), "rows")
for r in rows:
    print(r[10], r[1], "|", r[7], "|", r[9])
