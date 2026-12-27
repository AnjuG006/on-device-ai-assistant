# 25 private universities for an AI enabled campus

Sheet: `university_scores.xlsx`. Inputs: `data.csv`. Rebuild: `python score.py`.

## Features
| Feature | Weight | Why |
|---|---|---|
| NIRF 2025 University score | 30 | Overall strength, so capacity to adopt something new |
| NIRF 2025 Engineering score | 35 | Depth of the technical base that would run and use AI tools |
| Placed % | 20 | Pressure on employability, a reason to buy student-support tools |
| Median salary | 15 | Weak proxy for outcomes and ability to pay |

Each is min-max scaled across 34 private and deemed universities. Weights are a judgement.

## Why the top five
AI evidence below is shown for context and is **not** part of the score.
1. **BITS Pilani (92.5)**: top engineering score, high placement and salary. Announced an AI+ campus at Amaravati. https://telanganatoday.com/bits-pilani-to-set-up-ai-campus-in-amaravati-with-rs-1000-crore-investment
2. **SRM (77.7)**: strong engineering score and placement. Lists an AI centre of excellence with NVIDIA. https://newsitepreview.srmist.edu.in/?p=34354
3. **VIT (72.5)**: strong on both NIRF scores. Runs a Centre for AI Research. https://vit.ac.in/centers/cfair
4. **Amrita (70.8)**: high university score. Has a School of AI. https://www.amrita.edu/school/artificial-intelligence/bengaluru/
5. **Siksha 'O' Anusandhan (69.5)**: high placement and solid engineering score. News on 23 Dec 2026 says it plans an AI centre. https://odishabytes.com/odisha-sets-sights-on-ai-capital-tag-as-soa-plans-dedicated-ai-centre/?noamp=mobile

**Worth pitching early although ranked 8th:** Manipal (MAHE) has the clearest AI buying intent
found: https://www.manipal.edu/news-and-events/news/mahe-introduces-magic-to-power-ai-driven-academic-and-administ
It also has large cloud partners, so lead with sensitive data such as health records.

## Limits
- Figures come from a compilation of NIRF 2025 (https://www.dishastars.com/nirf-ranking/university
  and /engineering); the official site did not load. A few scores were matched against official
  search extracts. Verify on nirfindia.org, and check whether a newer edition is out.
- Placement and salary are reported by the institutes themselves.
- Candidates come from the NIRF top 100 universities; strong universities outside it are missed.
- A missing engineering score counts as 0, which pushes health-focused universities down.
