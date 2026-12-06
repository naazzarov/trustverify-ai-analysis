# Course rubric and evidence map

Based on the supplied evaluation deck (19 October 2026) and course-report grading form.
These are evidence links, not an awarded or guaranteed score.

| Criterion | Maximum | Concrete evidence |
|---|---:|---|
| Topic selection | 20 | Four research questions; contract-based analytics workflow; report §1 and docs/project_description.md |
| Literature application | 10 | Seven recent primary research works, comparative synthesis and design implications; report §2, refs.bib, docs/literature_review.md |
| Research and investigation | 20 | Independent Decimal/SQLite implementations; 48 clean + 336 faulty reports; original 144-call pilot; two matched 144-call runs with public data and paired branches, plus 48 compound faulty candidates with exact path scoring; report §§5–6 |
| Report format | 10 | English adaptation of supplied A4 SCU template, unchanged supplied wordmark, 12-point body, 1.5 spacing, section-based captions/equations and GB/T 7714 numerical references |
| Report quality | 20 | Formal tolerance, complete-case rules, actual results with intervals, retained failure pair, public-data attribution, threats to validity and reproducibility; report §§3–9 |
| Innovation | 10 | Measured separation of output structure and computational agreement; exact field localization even when a metric and chart repeat the same wrong value; replayable receipts; narrative blind-spot demonstration |
| Workload and attitude | 10 | Functional custom-CSV demo, 33 tests, raw requests/responses, frozen source snapshots, source code, editable 24-slide deck and coherent pushed commits |

## Assessment schemes

Overall course weights: attendance/participation 30%, final project 50%, documentation
20%. PPT plus project description and the report each account for 25% of the course.
A separate project assessment lists presentation 20%, peer evaluation 20%, instructor
60%. The documents do not specify how to combine these schemes, so they remain separate.
Final documentation is due in December 2026; no exact day is given.

The supplied requirements permit AI development tools and require individual delivery.
A strong defense requires understanding the implementation and the results, including
negative findings. Neither presentation quality nor this evidence map determines the grade.

## Boundaries a reviewer should see

- Controlled fault coverage is not a natural error-detection rate.
- Complete model-report correctness stays zero in the measured settings.
- Feedback supplies computational answers; equal calls do not mean equal information.
- The two matched runs use 0.5B and 1.5B from one model family and one seed. The planned 3B acquisition failed.
- Public data broaden the inputs, but curated 12-row templates do not establish broad generality.
- Student number appears only in the local submission edition, not public repository files.
