# Task 5: retrieval experiments

Model: gemini-3.1-flash-lite

| Setting | chunk_size | k | Search | Accuracy | Questions wrong |
|---|---|---|---|---|---|
| chunk 400 | 400 | 4 | similarity | 9/10 | 4 |
| chunk 800 (baseline) | 800 | 4 | similarity | 9/10 | 4 |
| chunk 1500 | 1500 | 4 | similarity | 8/10 | 4, 5 |
| k = 2 | 800 | 2 | similarity | 8/10 | 4, 5 |
| k = 8 | 800 | 8 | similarity | 9/10 | 4 |
| MMR, k = 4 | 800 | 4 | mmr | 8/10 | 4, 5 |
