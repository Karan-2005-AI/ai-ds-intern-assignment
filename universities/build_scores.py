"""Build the scored list of private universities that best fit an AI-enabled campus.

Inputs (all public, official):
  universities/nirf2025_university_top100.csv   NIRF India Rankings 2025, University category
  data/nirf_engineering_2025.html               NIRF India Rankings 2025, Engineering category
Output:
  universities/private_university_scores.csv    all candidates, scored and ranked (top 25 flagged)
"""
import csv
import difflib
import re

# ---- 1. NIRF engineering table ------------------------------------------------------------
html = open("data/nirf_engineering_2025.html", encoding="utf-8").read()
text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", html))
pat = re.compile(
    r"(IR-E-[A-Z]-\d+)\|+([^|]+?)\|+More Details.*?PERCEPTION \(100\)\|+[\d.]+\|+[\d.]+\|+[\d.]+\|+[\d.]+\|+[\d.]+\|+"
    r"([^|]+?)\|+([^|]+?)\|+([\d.]+)\|+(\d+)\|"
)
eng = {m.group(2).strip(): (float(m.group(5)), int(m.group(6))) for m in pat.finditer(text)}


def norm(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


eng_norm = {norm(k): (k, v) for k, v in eng.items()}

# ---- 2. Private (self-financed / private deemed) universities with engineering programmes ---
# Selection rule: private ownership + offers B.Tech + present in NIRF 2025 University top 100.
# (medical-only, women-only, agriculture and law universities are excluded by this rule)
rows = list(csv.DictReader(open("universities/nirf2025_university_top100.csv", encoding="utf-8")))
PRIVATE_KEYS = [
    "manipal academy", "birla institute of technology science", "amrita", "s r m institute", "vellore institute",
    "siksha", "kalinga institute", "chandigarh university", "jss academy", "amity", "symbiosis", "koneru",
    "kalasalingam", "shanmugha", "lovely professional", "upes", "graphic era", "sathyabama", "shiv nadar",
    "manipal university jaipur", "chettinad", "jain university", "christ university", "vignan", "bharath institute",
    "chitkara", "nitte", "maharishi markandeshwar", "sharda", "gandhi institute of technology and management",
    "manav rachna", "shoolini",
]
TECH_HUBS = {"bengaluru", "hyderabad", "chennai", "pune", "mumbai", "new delhi", "gautam budh nagar", "gautam buddha nagar",
             "greater noida", "faridabad", "gurugram", "noida", "coimbatore", "mohali", "chandigarh", "visakhapatnam", "kelambakkam"}

# NIRF lists MAHE's engineering college as "Manipal Institute of Technology" in the Engineering table
ALIAS = {norm("Manipal Academy of Higher Education-Manipal"): norm("Manipal Institute of Technology")}
# Universities outside the NIRF Engineering top 100 get a conservative estimate: 90% of the lowest top-100 score.
EST_UNRANKED = round(min(v[0] for v in eng.values()) * 0.9, 2)

WEIGHTS = {"eng": 0.30, "tlr": 0.20, "go": 0.15, "perception": 0.15, "oi": 0.10, "hub": 0.10}

out = []
for r in rows:
    nm = norm(r["name"])
    if not any(k in nm for k in PRIVATE_KEYS):
        continue
    nm_e = ALIAS.get(nm, nm)
    best = difflib.get_close_matches(nm_e, list(eng_norm), n=1, cutoff=0.6)
    eng_name, (eng_score, eng_rank) = (eng_norm[best[0]] if best else (None, (0.0, None)))
    # guard against wrong fuzzy matches: require shared first word
    if eng_name and norm(eng_name).split()[0] != nm_e.split()[0]:
        eng_name, eng_score, eng_rank = None, 0.0, None
    estimated = eng_name is None
    if estimated:
        eng_score = EST_UNRANKED
    city_l = r["city"].strip().lower()
    hub = 100.0 if any(h in city_l for h in TECH_HUBS) else 0.0
    f = {
        "eng": eng_score / 70.0 * 100,   # NIRF-Engineering score of 70 = 100 points (best private score is 67.0)
        "tlr": float(r["tlr"]), "go": float(r["go"]), "perception": float(r["perception"]),
        "oi": float(r["oi"]), "hub": hub,
    }
    f["eng"] = min(100.0, f["eng"])
    fit = sum(WEIGHTS[k] * f[k] for k in WEIGHTS)
    out.append({
        "university": r["name"].strip(), "city": r["city"].strip(), "state": r["state"].strip(),
        "nirf_univ_rank_2025": r["nirf_rank"], "nirf_univ_score": r["nirf_score"],
        "nirf_eng_name": eng_name or "", "nirf_eng_rank_2025": eng_rank or "not in top 100",
        "nirf_eng_score": eng_score, "eng_score_is_estimate": int(estimated),
        "tlr": r["tlr"], "go": r["go"], "oi": r["oi"], "perception": r["perception"],
        "tech_hub_city": int(hub > 0),
        "f_eng": round(f["eng"], 1), "ai_campus_fit_score": round(fit, 1),
        "source": "https://www.nirfindia.org/Rankings/2025/UniversityRanking.html ; https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html",
    })

out.sort(key=lambda x: -x["ai_campus_fit_score"])
for i, o in enumerate(out, 1):
    o["fit_rank"] = i
    o["in_top25"] = int(i <= 25)

cols = ["fit_rank", "in_top25", "university", "city", "state", "ai_campus_fit_score", "f_eng", "tlr", "go", "perception", "oi",
        "tech_hub_city", "nirf_univ_rank_2025", "nirf_univ_score", "nirf_eng_name", "nirf_eng_rank_2025", "nirf_eng_score",
        "eng_score_is_estimate", "source"]
with open("universities/private_university_scores.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(out)
print(len(out), "candidates")
for o in out:
    print(o["fit_rank"], o["university"], "|", o["city"], "| fit", o["ai_campus_fit_score"], "| eng", o["nirf_eng_name"], o["nirf_eng_rank_2025"], o["nirf_eng_score"])
