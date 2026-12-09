# AI Reflection – Midpoint (Phase I)

**AI-aided pair (Phase I):**
- Dominika Ignatowicz, K12522555
- Max Schubert, K11920581

  
## How we used the AI
We used Claude as a collaborator to suggest what to look at next from the initial setup, and to test our own readings of the plots against the data. We worked only on the existing model predictions, so the AI never ran or changed the model

## Speed versus effort
The AI produced working plots much faster than we could have written them but we had to check that they ran correctly and that they were relevant to our findings. The biggest struggle working with AI was due to misinterpretation of what we were asking it to do. Explaining what we actually wanted took significant time.

## Comparison with the human-only pair (Pair B)
Full side-by-side: [phase1/comparison.md](phase1/comparison.md).

**Different questions and insights.** The AI pushed us towards breadth. It reframed the always-failing intents as a task-level problem, and it suggested restricting to English-solvable intents and checking script and family. As a result we found things Pair B did not: the three intents that fail in every language, the gradual decline across languages, the `qa_factoid` sink, the Japanese advantage and, after the midpoint, the language clusters and the "podcast" token effect. Pair B looked at confidence and calibration, at whether translations of the same utterance flip the prediction, and at concrete English and German utterances. We never looked at confidence, even though it is central to our shared question. The AI did not suggest it, and we did not ask. Both pairs independently found that `calendar_remove` depends strongly on the language and that `qa_factoid` is a frequent wrong prediction.

**Visualization choices.** With AI-written code we used interactive Plotly charts (hover details, confidence intervals, sortable heatmaps) and benchmarked everything against English. Pair B wrote static matplotlib plots by hand and compared languages directly with each other, down to single utterances. Generating alternatives was cheap for us, so we tried more chart types. Polishing them (ordering, annotations, readable labels) still took manual iteration. The AI's first versions often had overlapping labels or missing reference lines that only became visible once the chart was rendered.

**Breadth versus depth.** We covered about nine analyses in roughly two days, and Pair B covered fewer in more detail (`calendar_remove`). Our depth did not come from the AI. It came from checks we added ourselves: paired sign tests instead of the suggested unpaired t-tests, threshold sensitivity, base rates for the script claim, and controlling for utterance difficulty in the podcast test.

**Speed versus verification.** The AI made us faster at producing plots but not at trusting them. We modified or partly rejected all five logged interactions. The AI produced script and family metadata without sources, suggested an unsuitable test, and gave code that failed across notebook cells. Pair B was slower but understood every line of its code.

**Confidence in conclusions.** Our claims rest on statistical checks (confidence intervals, paired tests, robustness to the threshold). We trust them because we checked them ourselves against the data, not because the AI stated them. Pair B's conclusions are more descriptive, with caveats: its calibration plot pools all languages, and its flip metric marks almost every utterance as flipped. Its utterance-level examples ground our aggregate patterns, so the two pairs together are more convincing than either alone.

## Best practices
Bring our own reading first and ask the AI to test it. Ask for the smallest step and a list of defaults. Check AI facts with base rates, paired tests and sensitivity checks. Ask the AI to challenge the framing, not only to produce plots. 

## What we would do differently
Ask for a list of the AI's defaults at the start, add a calibration view, and audit a sample of misclassified utterances by hand to test why the always-wrong intents fail. 

