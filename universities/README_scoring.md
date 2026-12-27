# Part C – Private universities best fit for an AI-enabled campus

**Sheet:** [`private_university_scores.csv`](private_university_scores.csv) (32 candidates scored, top 25 flagged `in_top25 = 1`)
**Rebuild:** `python universities/parse_nirf.py` then `python universities/build_scores.py`

## Data – only public, official numbers
| File | What | Source |
|---|---|---|
| `nirf2025_university_top100.csv` | NIRF India Rankings 2025, *University* category: rank, score, city, state and the 5 official sub-scores for every ranked university | https://www.nirfindia.org/Rankings/2025/UniversityRanking.html |
| `data/nirf_engineering_2025.html` | NIRF India Rankings 2025, *Engineering* category | https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html |

Candidate rule: **privately managed (self-financed / private deemed) university + runs B.Tech programmes + inside the NIRF 2025 University top 100**. That gives 32 candidates; medical-only, women-only, agriculture and law universities are excluded by the rule. The top 25 by fit score are the answer.

## What I scored on, and why (the buyer is Coding Pro: AI exams, AI interviews, job preparation)
| Feature | Weight | Where it comes from | Why it matters for an AI-enabled campus |
|---|---|---|---|
| Engineering depth (`f_eng`) | 30 % | NIRF Engineering 2025 score ÷ 70 × 100 (cap 100). Not in engineering top 100 → estimated at 90 % of the lowest listed score and flagged `eng_score_is_estimate = 1` | Large B.Tech/AI/DS cohorts are the students who sit AI exams and AI interviews. This is the biggest driver of volume. |
| Teaching, learning & resources (TLR) | 20 % | NIRF sub-score | Faculty, labs and spend per student = ability to pay for and run a new platform. |
| Graduation outcome (GO) | 15 % | NIRF sub-score | Universities that already measure placements and higher studies care about job-prep tooling. |
| Perception | 15 % | NIRF sub-score | Leadership with a brand to protect adopts "AI-enabled campus" as a marketing position quickly. |
| Outreach & inclusivity (OI) | 10 % | NIRF sub-score | Broader intake (regional, women, first-generation learners) = more students who need structured job prep. |
| Tech-hub city | 10 % | My judgement: city in a major IT cluster (Bengaluru, Hyderabad, Chennai, Pune, Mumbai, NCR, Coimbatore, Mohali/Chandigarh, Visakhapatnam) | Easier industry partners for AI interviews and internships; faster sales cycle (shorter travel). |

**Deliberately left out:** NIRF *Research (RPC)* – research output does not predict who buys exam and interview tooling.

## Top five and why they are on top
| # | University | Fit | Why |
|---|---|---|---|
| 1 | Amrita Vishwa Vidyapeetham, Coimbatore | 79.3 | Strong engineering (NIRF-Eng #23), second-highest TLR in the set (76.9), very good graduation outcome (81.9), in a tech city. No weak spot. |
| 2 | SRM Institute of Science and Technology, Chennai | 78.2 | NIRF-Eng #14 (second-best engineering score of the 32 after BITS), GO 82.5 (second-best), Chennai IT corridor. Lower Perception (44.2) and TLR (70.3) are why it is not #1. |
| 3 | Chandigarh University, Mohali | 74.0 | NIRF-Eng #31, high OI (74.3) = broad intake, Mohali IT cluster. Pulled down by lower Perception (39.7). |
| 4 | Symbiosis International, Pune | 73.1 | Pune is a major IT city (tech-hub flag), TLR 73.5, Perception 46.2. Engineering depth is lower (NIRF-Eng #46), so it is "good location + resources" rather than "strongest engineering". |
| 5 | Amity University, Gautam Buddha Nagar | 69.5 | NIRF-Eng #37, NCR hub, big cohorts. Lowest Perception of the five (29.0). |

BITS Pilani (#6, 68.3) has the best engineering score in the set (95.7 points) but Pilani is not on my tech-hub list and its OI (61.4) is among the lowest, so it falls just outside the top five. VIT (#8) has the best GO (83.4) and Perception (58.8) of all 32 but a lower TLR (60.6) and no tech-hub points.

## Honest limits (fix in week one)
* "Offers B.Tech AI & DS" is **not** a feature yet – it needs a per-university website check that I did not have time to do. It would be the first feature I add.
* Weights are my judgement, not fitted to sales data. With real conversion data they should be re-fitted.
* The tech-hub flag is a simple city list; it does not measure actual industry presence.
* NIRF Engineering lists only the top 100, hence the estimated engineering score for 10 of the 32 universities (7 of the top 25), flagged `eng_score_is_estimate = 1` in the sheet. Manipal (MAHE) is scored using its engineering college, Manipal Institute of Technology (NIRF-Eng #59).
* Whether a university is "private" comes from my own knowledge of the names, not from NIRF data; check the 25 names before quoting them externally.
