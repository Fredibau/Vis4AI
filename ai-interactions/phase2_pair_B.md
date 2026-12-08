# AI Interaction Record

Pair B (Frederik Bauer, Benjamin Levi) – Phase II, AI-aided. Tool: Claude Code in VS Code, with access to the repository and the Phase I results.

## Log
| Date | Request (summarised) | AI suggestion | Accepted / modified / rejected – why | Effect on analysis |
|---|---|---|---|---|
| **6 Dec** | *Based on our Phase I results and the midpoint feedback, propose a Phase II direction that explains the observed language differences from inside the model.* | Main question: does the model represent sentences by language or by meaning (intent)? Use a stratified sample of 300 utterances in all 52 languages to keep translations aligned. | **Accepted.** The sample preserves the parallel structure across languages while keeping the computation feasible on a CPU. | Defined the Phase II research question and data basis. |
| **6 Dec** | *Implement the extraction of sentence embeddings from Laya's encoder at several layers, consistent with the Phase I setup.* | Extraction script that saves mean-pooled utterance representations per layer and verifies that the recomputed predictions match Phase I. | **Modified.** The first version matched Phase I in only 74% of cases due to a different input format; after correction the agreement was 100%. | Guaranteed that the embeddings correspond exactly to the behaviour analysed in Phase I. |
| **7 Dec** | *Analyse the embeddings with at least two techniques and visualise the results, stating the question of each chart and annotating the findings.* | UMAP projections (coloured by language vs. intent) and a k-nearest-neighbour analysis per layer and per language, linked to Phase I accuracy. | **Accepted** the techniques; **modified** the figures after visual inspection (overlapping labels and annotations). | Main result: language dominates the early layers, meaning peaks in the middle layers; alignment with English explains per-language accuracy (r = 0.96). |
| **7 Dec** | *Add an interpretation below each visualisation.* | Short interpretation under each chart and a condensed conclusion with limitations. | **Modified.** Kept as clearly labelled *AI interpretations*; we add our own *human interpretations* next to each chart. | Separates AI-generated from human reasoning and lets us compare both. |
| **7 Dec** | *Extend the Phase II analysis to the open question from part 1: why don't the weak languages align with English (script, tokenisation or training data)?* | Third technique: tokenizer statistics (token ratio vs English, fragmentation, unknown tokens, script) linked to Phase I accuracy and the layer-12 alignment, incl. a within-language check (wrong vs right sentences). Tool: Claude (claude.ai) | **Accepted** the analysis design; AI interpretations written by Claude Code from the real outputs, human interpretations written by us. | Main finding: languages split into more tokens than English have lower accuracy (ρ = −0.86) and weaker layer-12 alignment (ρ = −0.82), also within Latin and non-Latin scripts, but inside a language wrong sentences are not split more than right ones (25 of 51 languages), so tokenisation marks the weak languages without being shown as the cause. |

## Failure patterns observed

* **Silent errors:** the first extraction script ran without errors but produced results inconsistent with Phase I; only the explicit comparison revealed the problem.
* **Unchecked visual output:** annotations and labels overlapped until the rendered figures were inspected.
* **AI-driven direction:** the techniques and metrics were mainly proposed by the AI, which sped up the work but reduced our own contribution to the analysis design compared with Phase I.

## Emerging best practices

* **Validate AI-generated code against known results** (here: the Phase I predictions).
* **Derive interpretations from computed values**, not from the AI's expectations.
* **Inspect rendered figures**, not only the code that produces them.
* **Understand every result before presenting it** – responsibility for the conclusions remains with us.
