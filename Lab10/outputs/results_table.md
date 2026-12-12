| Version | Technique | Auto-check pass rate | Avg human score (1-5) | Avg judge score (1-5) | Consistency across 3 runs |
|---|---|---|---|---|---|
| v1 | Baseline | 0% (15 outputs) | 2.32 | 3.24 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v2 | + Role and audience | 0% (15 outputs) | 2.56 | 2.92 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v3 | + Constraints and JSON schema | 100% (15 outputs) | 4.08 | 4.52 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v4 | + Few-shot example | 100% (15 outputs) | 3.80 | 3.56 | 5/5 topics same result in all 3 runs, spread 0.00 |
| v5 | + Self-check | 100% (15 outputs) | 3.76 | 4.12 | 5/5 topics same result in all 3 runs, spread 0.00 |
