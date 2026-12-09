# Pair comparison, Phase II (AI-aided vs. human-only)

Pair A (Max Schubert, Dominika Ignatowicz) worked **human-only**: [pair_A_human/phase2_human.ipynb](pair_A_human/phase2_human.ipynb).
Pair B (Frederik Bauer, Benjamin Levi) worked **AI-aided**: [pair_B_ai/phase2_embeddings.ipynb](pair_B_ai/phase2_embeddings.ipynb), [pair_B_ai/phase2_tokenization.ipynb](pair_B_ai/phase2_tokenization.ipynb), AI record in [../ai-interactions/phase2_pair_B.md](../ai-interactions/phase2_pair_B.md).

*This comparison was drafted with an AI assistant from both pairs' notebooks and records and then reviewed by the group. For the notebook itself, Pair A used AI only within the allowed light use: a section outline for the notebook, explanations of library documentation, and explanations of error messages. It generated no analysis code or interpretations.*

## Shared direction and how the pairs developed it
Both pairs started from the question agreed in [README.md](README.md): does Laya represent an utterance by its *language* or by its *meaning* (intent), and does that explain why some languages fail? Both used the same 300 parallel utterances in 52 languages (15,600 vectors).

| | Pair A (human-only) | Pair B (AI-aided) |
|---|---|---|
| Layers | last layer only | layers 0, 4, 8, 12, 16, 20, 22 and the last layer |
| Overview | PCA, coloured by language and by intent, with silhouette scores | UMAP at layers 4, 12 and last, coloured by language and by intent |
| Technique 1 | kNN **classifier** (k = 10, leave-one-out) on English: does a neighbour vote recover the intent where Laya fails? | kNN **neighbour shares** per layer: same intent / same language / own translation |
| Technique 2 | cosine similarity to each sentence's own English translation, vs. Phase I accuracy; language × language similarity heatmap ordered by clustering | translation retrieval at layer 12 (is the nearest English sentence its own translation?), vs. Phase I accuracy |
| Technique 3 | – | tokenizer statistics (token ratio vs English, fragmentation, unknown tokens, script), with a within-language check |
| Phase I link | per *intent* (failing intents, `qa_factoid`, `email_query` → `email_sendemail`) and per *language* | per *language* only |

## Insights found by one pair but missed by the other
**Found by both, independently.** The strongest result of Phase II showed up in both pairs, each with its own metric and layer. Languages that the model places close to English are the languages it classifies correctly:
- Pair A: mean cosine to the own English translation, last layer, Spearman ρ = 0.96.
- Pair B: translation retrieval at layer 12, Pearson r = 0.96.

The effect also holds for single sentences. Correctly classified sentences are closer to English (Pair A: cosine 0.44 vs 0.26) and find their translation more often (Pair B: 63% vs 44%). Both pairs name the same weak languages (am-ET, km-KH, my-MM, ka-GE, mn-MN). Both conclude that this is a correlation, not proof of cause.

**Only Pair B (AI-aided).**
- **Where in the network language turns into meaning.** Early layers are dominated by language (86% same-language neighbours at layer 0). Meaning peaks at layer 12 (65% same intent, 38% own translation), and the intent signal fades again towards the last layer.
  - Pair A only looked at the last layer and therefore could not see this peak. It names the missing layers as a limitation.
- **A step further on *why* the weak languages don't align.**
  - Languages that the tokenizer splits into more tokens than English have lower accuracy (ρ = −0.86) and weaker alignment (ρ = −0.82), also within Latin and within non-Latin scripts.
  - Inside one language, however, wrong sentences are not split more than right ones (25 of 51 languages, median gap +0.00).
  - So tokenisation marks the weak languages but is not shown to cause the errors. Training data remains the best guess.

**Only Pair A (human-only).**
- **Intent-level failures happen at the decision stage, not in the representation.**
  - On the intents that fail even in English, a simple neighbour vote recovers much of the intent that Laya misses: `email_query` 0.80 vs Laya 0.00, `calendar_query` 0.53 vs 0.13. The vote beats Laya on 7 of the 8 intents where Laya is below 0.5, and on none of the 12 where it is at least 0.5.
  - This connects directly to the Phase I error pattern: 65% of the `email_query` errors land on `email_sendemail`.
  - Pair B never looked at intents, so it could not see that some failures are not language problems at all.
- **The main PCA direction separates commands from questions**, and `qa_factoid` sits at the far "question" end. This gives a possible representational reason why `qa_factoid` is the most common wrong label in Phase I.
- **A language × language similarity heatmap ordered by hierarchical clustering.** It shows the weak languages as their own block, far from English and the European languages.

**Overall.** Together, the two pairs give two different reasons for failure:
- Weak *languages* are not mapped onto the English meaning (both pairs).
- Some *intents* carry the right information in the space, but the final decision gets them wrong (Pair A only).

## How the visualization choices differed
- **Projection.** Pair A chose PCA plus silhouette scores. PC1 + PC2 cover only 35% of the variance, and both silhouettes are slightly negative, so the projection shows neither language nor intent clusters. Pair A reported this honestly and used it to motivate the next two techniques. Pair B chose UMAP on three layers, which shows clear language islands early on and intent clusters at layer 12. Pair B checked these UMAP impressions with kNN because "UMAP distorts distances".
- **Annotation.** Pair B's figures were annotated in boxes and arrows after its AI record notes that labels overlapped until the rendered figures were inspected. Pair A's figures carry fewer on-chart annotations: two text labels on the PCA, one note each on the scatter plot and the heatmap. Pair A's kNN bar chart has none.
- **Colour for 52 languages.** Neither pair solved this fully. Both coloured 52 languages without a usable legend, and Pair B says so explicitly ("no legend: just look for islands").
- **Interpretation.** Pair B wrote an *AI interpretation* and a separate *human interpretation* under every chart, which makes the AI's contribution visible. Pair A's interpretations are all its own.

## Breadth vs. depth
- **Pair B was broader.** It used three techniques across seven layers and followed the open question one step further (tokenisation), adding a within-language control that turned a strong correlation into a more careful conclusion.
- **Pair A went less wide but in a direction the AI-aided pair did not take.** It used one layer and two techniques plus PCA, but analysed per intent and tied the results back to specific Phase I errors.
- **The same pattern as in Phase I.** There, the AI-aided pair (then Pair A) also covered more ground, while the human-only pair went into specific cases. The pattern repeated after the roles switched, so it looks like a property of working with AI rather than of the people.

## Speed vs. verification overhead
- **Pair B produced the larger amount of analysis in about two days** (6–7 Dec, according to its AI record). Verification was real extra work:
  - The AI-written extraction script first agreed with Phase I on only 74% of predictions, because of a different input format, and ran without any error. Only an explicit comparison with Phase I revealed the problem; after the fix the agreement was 100%.
  - Figures had to be fixed after visual inspection.
  - Pair B also notes that the AI proposed most techniques and metrics, which reduced its own share of the analysis design compared with Phase I.
- **Pair A spent about 5.5 hours** (its process notes): 30 minutes each on setup, projection and comparison, and about 2 hours on each technique. It had no AI output to verify. Its time went into choosing the right question and implementing it, especially for technique 2. In its process notes it lists what AI would have changed: more and less basic techniques, faster code, and a broader comparison.

## Confidence in conclusions and the evidence behind it
- **The language result is the most trustworthy finding of Phase II.** Both pairs are confident about it, and the independent agreement adds to that confidence: two pairs, two metrics (cosine distance and translation retrieval), two layers (last and 12), the same ρ/r = 0.96 and the same weak languages.
- **Pair B is more confident about *where* and *why*.** It has the layer sweep for where in the network this happens. For why, it ran a within-language test that rules out the simplest causal story (tokenisation). Its conclusion is the most carefully hedged of the two: tokenisation is a marker, not a shown cause.
- **Pair A is less confident about its intent result, and says so.** With 15 English sentences per intent, one or two sentences change a score by 0.07–0.13, so the result is "a clear tendency rather than absolute proof".
- **Both pairs share a limitation.** Laya predicts from the same vectors that are analysed, so a correlation between representation and accuracy is partly built in. Both pairs state this.
- **Evidence for an AI-specific risk.** The AI-aided pair's most serious problem, the 74% extraction mismatch, was a silent error that would have invalidated every downstream result if no one had checked against Phase I.
