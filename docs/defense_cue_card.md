# TrustVerify defense cue card

## Opening, about 25 seconds

“This chart can repeat the same wrong number as the report and still look
consistent. TrustVerify recomputes the statistic from the source data and checks
each reported field against that result. I measured which discrepancies the
checker finds and which fields a model actually repairs after receiving feedback.”

## Three exhibits to show

| Slide | What to point at | What to say |
|---|---|---|
| 8 | 48/48 rejected under each checker, 48/48 exact localizations only under full verification | “A red flag says the report is wrong. The list of findings tells the reader what to fix.” |
| 15 | Mean changes from 5.6 to 14.3, chart still holds the observations | “The number changes, but this chart still disagrees. That is why I counted correct metrics and complete reports separately.” |
| 16 | Receipt: 18 reported, 17.5 expected | “Replay reproduces this failed check. The receipt preserves evidence, including a discrepancy.” |

## Demo, about 90 seconds

1. Open the bundled `ratio-02` case with **Wrong numeric answer**. Verify, and
   point to 266.71% reported versus 263.46% expected.
2. Click **Recompute from contract**. Explain that the Python calculation uses
   nine complete rows and computes a ratio of sums. No model is needed for the demo.
3. Switch to **Unsupported causal prose** and verify. Read the scope notice:
   the structured fields pass, but that pass does not establish the causal claim.
4. If time permits, show the stored receipt replay. It prints `"replayed": true`
   and `"status": "fail"`. Slide 16 is the offline fallback.

## Answers to have ready

- **Why use a model if Python can calculate it?** Python supplies exact,
  independent checks within the tolerance. The study asks what the model
  fixes after feedback, not whether the model is needed for arithmetic.
- **What is original?** The working verifier groups evidence by field, finds
  errors even when a chart and metric repeat the same wrong value, and packages
  the check so another person can replay it. The arithmetic is standard.
- **Do the results generalize?** The matched model runs use one model family,
  one seed and 24 fixed tasks. The provider's repeated-token aborts are listed
  separately from completed but incorrect responses.

Practice the explanation aloud once without reading the slides. Open the slide
PDF before class so fonts and network access cannot interrupt the presentation.
