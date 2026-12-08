# Phase II – What did the model learn? (open the box)
Deadline: 09.12.2026 · Pair A = human-only · Pair B = AI-aided (roles switched)
Each pair: at least 2 techniques (e.g. PCA/UMAP, kNN, attention, saliency), compared/combined.

## Common direction
- **Phase I findings to dig into:**
  - Accuracy differs a lot between languages: English ~59%, some languages below 20% (e.g. am-ET, my-MM, km-KH).
  - Translations of the same utterance often lead to different predictions (flips).
  - Some intents (e.g. `calendar_remove`) depend strongly on the language, and `qa_factoid` is a frequent wrong prediction.
- **Main question:** Does Laya represent an utterance by its *language* or by its *meaning* (intent), and does that explain why some languages fail?
- **Data / layers used:**
  - Same model (Laya Multilingual, pretrained, no fine-tuning) and the same 20 intents as Phase I.
  - MASSIVE test utterances in all 52 languages, kept parallel, so every utterance appears in every language.
  - Mean-pooled sentence vectors from Laya's mmBERT encoder at several layers (0–22 and the last layer), extracted with [src/extract_embeddings.py](../src/extract_embeddings.py).
  - Check: the recomputed predictions match Phase I.
- **Initial visualization:** a 2-D projection (PCA/UMAP) of the embeddings, coloured once by language and once by intent.
- **Techniques:** each pair uses at least two techniques and links them back to the Phase I accuracy per language. Pairs choose their techniques independently.
- **From the midpoint feedback:**
  - Every chart states the question it answers.
  - Findings are annotated directly on the chart, not only described below it.
  - Heatmaps are ordered meaningfully: intents by overall accuracy, languages by similarity (e.g. hierarchical clustering).
  - The comparison of the AI-aided and human-only pairs is part of the reflection (Phase I: [../phase1/comparison.md](../phase1/comparison.md), Phase II: [comparison.md](comparison.md)).
