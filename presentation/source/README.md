# Presentation source

`build.mjs` creates the 24-slide deck from the archived result summaries. The released
PowerPoint is already editable; this source is optional for programmatic revisions.

## Requirements

- Node.js with `@oai/artifact-tool` resolvable in the module search path; the deck was
  built with artifact runtime 26.1205.10035.
- Python 3 for document metadata and the cover wordmark's native PowerPoint color effect.
- Avenir Next and Menlo. Use the slide PDF for fixed-layout viewing on systems
  that do not have these fonts installed.
- For release validation and embedded chart-data workbooks, the presentation toolkit
  directory supplied as `PRESENTATION_SKILL` and its runtime environment. This authoring
  library/toolkit is not redistributed in this repository.

From the repository root in that configured runtime:

```bash
node presentation/source/build.mjs
```

Output goes to ignored `.build/final-review/slides/`. Set `SLIDE_OUTPUT` to select a new filename.
The release finalizer refuses to overwrite an existing output. Without the presentation
toolkit, the source exports a draft PPTX but does not claim full release validation
or workbook materialization. The checked-in release includes four native charts, their
embedded workbooks, ten native tables, editable JSON text and speaker notes.
Set `SLIDE_ARTIFACT_PREVIEWS=1` to generate intermediate PNGs.

`presentation/evidence.json` describes the original study; `study_evidence.json` is
regenerated from the November run by `python3 scripts/study_artifacts.py`.
Regenerate the December summary `followup_evidence.json` with
`python3 scripts/followup_artifacts.py`. The cover artwork is conceptual.
PowerPoint applies a duotone effect to the supplied monochrome SCU wordmark, with
red lettering on the same navy background as the slide.
