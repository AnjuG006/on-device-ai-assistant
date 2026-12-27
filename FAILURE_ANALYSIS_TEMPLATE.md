# Three worst failures and next fixes

Complete this after reviewing the actual evaluation CSVs. Do not invent failures or claim fixes were tested unless they were.

| Rank | Question ID | What the assistant answered | Why it failed (evidence/page) | Proposed fix | How to test the fix |
|---|---|---|---|---|---|
| 1 | [ID] | [actual answer] | [retrieval miss / incomplete context / unsupported generation / wrong citation] | [specific change] | [repeat this question and the full benchmark] |
| 2 | [ID] | [actual answer] | [evidence] | [specific change] | [test] |
| 3 | [ID] | [actual answer] | [evidence] | [specific change] | [test] |

Potential fixes to consider only when supported by the observed failure: adjust chunk size/overlap; increase or decrease retrieved passages; add a retrieval score threshold; improve PDF text/table extraction; add a reranker; or make the answer prompt require explicit citations and abstention when evidence is insufficient.
