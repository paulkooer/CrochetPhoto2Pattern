# 🧶 CrochetPhoto2Pattern

[Simplified Chinese](README_ZH.md) | **English**

[![CI](https://github.com/paulkooer/CrochetPhoto2Pattern/actions/workflows/ci.yml/badge.svg)](https://github.com/paulkooer/CrochetPhoto2Pattern/actions/workflows/ci.yml) [![Version: 0.2.0 beta 3](https://img.shields.io/badge/version-0.2.0--beta.3-orange.svg)](CHANGELOG_EN.md) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> A local amigurumi design tool: analyze a photo, review proportions and parts, then generate a crochet draft.

> **Release status: Beta.** Automated checks prove only that a pattern satisfies the
> current stitch arithmetic and shaping rules. They do not replace gauge swatches or
> physical test crochets. Verify dimensions, tension, and assembly before publishing a
> generated pattern. See [System Status and Release Gates](docs/system-status.md).

This README describes the current `main` branch. The version badge reflects the package
version in `pyproject.toml`; entries under [Unreleased](CHANGELOG_EN.md#unreleased) may not
be included in a published release.

**Language:** Simplified Chinese is the default. Choose **English** under “语言 / Language” at the
top of the sidebar, or open the app with `?lang=en`, to use English for the main path: navigation,
sidebar, photo review, manual input, the result page and its download buttons. Full English
localization is not yet available: the 2D grid tab, the local-edit panels, trial records, the
doll/cardigan/working-path tools and command-line help remain in Chinese. So do generated patterns
and every downloaded file, which are identical in both languages. For those parts, interface names
in this README are translations, not the labels shown.

Photo analysis now runs locally by default. Cloud LLM interfaces, credential settings, and SDK dependencies have been removed. Review proportions and parts before generating; `--local` remains compatible with older commands.

Migration: remove provider key/Base URL arguments from library constructors and replace `vision_mode="ai"` with `"local"`. Historical patterns retain provenance and usage on import. Run `uv sync --locked` to update the installed dependency environment.

## Project scope and evidence levels

The project aims to generate reviewable patterns, not to present model output as a
finished, validated product. Its evidence is split into three non-interchangeable levels:

1. **Structural correctness (covered):** round-by-round stitch counts, increase/decrease
   topology, input boundaries, exports, and packages are checked automatically.
2. **Photo generalization (not established):** this requires a stratified, authorized
   real-photo dataset; synthetic images are not a substitute.
3. **Physical crochetability (not established):** this requires separate calibration and
   holdout trials measuring size, yarn consumption, and active time.

Generated results are design drafts and starting points for test crocheting. Until levels
2 and 3 are complete, size, material usage, and physical crochetability must not be
described as validated outcomes.

**Why "executable correctness" matters here:** research on vision-language models for
crochet ([CrochetBench, ACL 2026](https://arxiv.org/abs/2511.09483)) shows model
performance drops sharply when evaluation moves from surface-level similarity to
executable correctness — models describe well but rarely produce workable instructions.
This project therefore treats the pattern as a checkable artifact: the result page runs
an algebra/self-check and blocks Markdown, PDF and CrochetPARADE exports when it fails.
The backup and parameter JSON downloads remain available and do not imply a passing check.
The evaluation protocol reports
two [CrochetPARADE](https://crochetparade.org) measures: `parade_export_rate` permits
constructions the exporter declares unsupported, while `parade_complete_rate` counts only
strictly complete exports. Open ring starts for separate skirts and cross-part reserved-loop
joins remain unsupported, so the former passing does not imply a complete translation.
The exported DSL can be pasted into their locally-run web app for structural analysis,
3D rendering, and stitch-tension checks; these do not establish physical correctness.

## Features

Unknown part names remain available for review. Remove mistaken labels or select supported parts before generation; unsupported anatomy is no longer replaced by a small sphere. Existing custom-structure backups remain importable.

- Photo upload, plus manual and 2D grid workflows.
- An opt-in [dressed-doll construction prototype](docs/dressed-doll-design.en.md) in the manual tab:
  explicit hair, hat, palm/wrist, shoe, garment, skirt and bag structures with editable inputs and
  printable instructions. Manually configured; physical fit and photo reconstruction remain unverified.
- A [manual construction reader](docs/construction-roadmap.en.md) for explicit foundations, armholes,
  row-edge pickups, buttonholes and seams, with source checks and printable row tables. This does not
  infer those methods from a photograph.
- Local photo analysis: candidate head-box checks and silhouette analysis without
  an LLM API key. The Photo UI starts from an unconfirmed template and shows contour hints;
  the noninteractive CLI automatically adds ear, skirt and tail candidates when detected.
  These heuristics are uncalibrated and can be wrong.
- GrabCut subject segmentation shared once per generation across palette, profile,
  and color bands, with repeatable initialization and fallback when extraction fails.
- Optional pose landmarks on Python 3.11–3.12 for shoulder/hip/knee measurement; Linux
  also requires EGL/GLESv2 and safely falls back when the native runtime is unavailable.
- Photo-derived yarn palettes, longitudinal color bands, and CIEDE2000 color matching.
- Versioned template geometry with part instances, mirrored pairs, rotations, attachment
  anchors, and explicit inference provenance. Heuristics are uncalibrated; no confidence
  percentage is claimed. This is not full 3D reconstruction.
- Gauge-aware, round-by-round stitch generation with executable six-section shaping.
- Crochetability floors: first generation is refused when the widest head or body round has
  fewer than 18 stitches, with a warning below 24. Photo review and manual input preview
  per-part counts before generation and suggest the smallest single change of target height,
  head ratio or gauge; edits and imports of existing work only warn. Thresholds follow the
  repository's reference patterns and do not validate finished size.
- Proportion styles: photo head ratios are compressed into a Q-style 1:2–1:3 doll range by
  default, with balanced (1:2–1:4.5) and photo (unchanged) options. Review shows
  "photo ≈ 1:5.0 → doll ≈ 1:2.5", and the original ratio is kept as provenance. The face box
  is expanded into a head box (height ×1.5, width ×1.2) to include forehead and hair; this
  prior is not yet calibrated on authorized photos, and the head box remains adjustable.
- **CrochetPARADE export:** translate the pattern into the
  [CrochetPARADE](https://crochetparade.org) DSL (result page / `--parade`) for
  independent 3D rendering and stitch-tension analysis. Evaluation reports both
  `parade_export_rate` (allowing declared exceptions) and the strict
  `parade_complete_rate`.
- Correct multiplicity accounting for paired arms, legs, and ears across stitches,
  materials, time estimates, exports, and progress.
- Photo recognition pauses for review: crop the subject, inspect the outline/head box,
  correct head proportions and parts, then generate locally.
- An optional blue body box excludes foreground outside the selected region from
  shape measurement. Backups and resizing retain both the original silhouette and
  reviewed body profile. The box cannot recover missing foreground or measure cm;
  body colors only inherit its vertical interval.
- Enable the foreground brush to add missed regions or erase background directly
  on the photo. Each completed stroke updates geometry and colors; undo the last
  20 strokes or restore automatic segmentation. Backups retain the resulting pattern
  and silhouette summary, but omit the brush mask; restoring a backup cannot recover the
  selection or establish whether it was manually corrected.
  Part names still need review; hidden or cropped-out anatomy cannot be recovered.
- Form-based part size/quantity/position/attachment editing and a per-round stitch table,
  plus session undo/redo (up to 12 snapshots / 8 MB) and before/after comparisons.
  Canonically unchanged submissions retain the current result and redo history. Reapplying
  the same dimensions also retains sizing provenance when structure and analysis agree.
- **Part-level yarn colour selection:** choose colours for a whole part, one physical copy,
  or the head and body sections of a one-piece part. Preview affected rounds and materials,
  then apply or cancel; whole-part choices can preserve existing stripes or replace all
  colours. Single-copy selection requires stable instance IDs. The 3D preview colours each
  copy; a custom name also needs a screen swatch, and a name without one is neutral gray
  rather than the part's previous yarn colour. Round stripes are not drawn in 3D. See the
  [colour selection guide](docs/part-color-selection.en.md).
- One per-color yarn purchase list with a separate subtotal; optional ball labels and
  weighed swatches refine grams, metres, and whole-ball counts for parts matching the
  swatch's recorded gauge. Other gauges retain heuristic estimates. Estimates include a
  configurable allowance (10% by default), and the same yarn specification applies to all colors.
  Preview changes to grams, metres, ball counts, allowance, labels and swatch origin before
  applying, or cancel while retaining current work, progress and notes.
- Stage timings, fallback reasons, and a runtime budget. Historical imported results retain their original usage metadata.
- Strictly validated advanced structure editing with local regeneration.
- Separate-head neck openings: preview an exact stitch target such as 16, with executable
  final decreases, actual joining-round references, matching assembly/exports and project
  recovery. Applies to separate heads; resizing retains the target and rejects incompatible
  smaller heads. See the [opening guide (Chinese)](docs/project-format.md#%E7%8B%AC%E7%AB%8B%E5%A4%B4%E9%83%A8%E7%95%99%E5%8F%A3).
- Resizing preserves edited structures; explicit diameters, cup depths, and colors affect generation. Edited pattern gauge is shared by materials, exports, previews, and regeneration.
- Hats and separate skirt tubes can use their own swatches. Preview each change before
  applying; dimensions, materials, exports and saved projects use the same per-part gauge.
  Attached skirts retain body gauge. See the [garment guide (Chinese)](docs/project-format.md#%E5%B8%BD%E5%AD%90%E4%B8%8E%E7%8B%AC%E7%AB%8B%E8%A3%99%E7%AD%92%E5%AF%86%E5%BA%A6).
- Editable 2D grid projects for tapestry, C2C, and cross-stitch workflows, with single-cell,
  rectangle and whole-grid replacement between existing palette colors. Failed generation,
  restoration or editing preserves the current grid and undo/redo history; downloads match
  the displayed result. See the [grid-project guide (Chinese)](docs/project-format.md#%E5%B9%B3%E9%9D%A2%E7%BD%91%E6%A0%BC%E5%B7%A5%E7%A8%8B%E4%B8%8E%E4%BF%AE%E8%89%B2%E5%8E%86%E5%8F%B2).
- Stitch-arithmetic and supported round-notation checks, an editor calculator for
  consumed/output stitches and increases/decreases, ring charts, progress tracking, per-color bills of
  materials, share links, SQLite history, JSON backup, Markdown, and optional PDF export.
- Unselected skin/body yarn colors are labeled as awaiting selection. PDF lists each part's
  base color; a blank round color inherits that part color. Backups retain the original values.
- Explicit stitch order is preserved in Markdown, symbol strips and CrochetPARADE,
  including mixed shaping and nested repeats. Aggregate-only export counts inferred
  placement separately; prose-only placement hints and special techniques still need review.
- Opt-in stitch-parent inspection maps explicit formulas to the preceding round's stitch
  indices, including scoped FLO/BLO. Browse 24 operations per page and download that window
  as SVG/JSON; this shows associations rather than physical shape or tension. See the
  [inspection guide (Chinese)](docs/project-format.md#%E9%80%90%E9%92%88%E8%BF%9E%E6%8E%A5%E6%A0%B8%E5%AF%B9).
- Scoped front/back-loop notation, such as `BLO((2X,V)×6)` or `4sc-FLO`, retains
  counts and exact loop positions through checks, charts and exports. F/B labels mark
  chart positions; unresolved loop instructions stop that part's DSL export for review.
- Preserve explicit `inv-sc2tog` technique identity in counting, edits, backups and printed
  notation. The current DSL/chart subset requests review for invisible decreases instead of
  substituting ordinary decreases. Charts retain the pattern's actual round numbers.
- Consecutive +6 rounds specify end/center placement directly, such as `(X,V,X)×6`.
  Numeric edits update affected neighboring instructions while retaining finishing steps.
- EXIF orientation correction and defensive image/input size limits.
- Authorized-photo evaluation and independent physical-trial tooling.

## Technology

- Python 3.11–3.14
- Streamlit 1.66.1+ (declared, verified floor)
- Pydantic v2
- OpenCV / Pillow / NumPy

## Quick start

### Install

```bash
git clone https://github.com/paulkooer/CrochetPhoto2Pattern.git
cd CrochetPhoto2Pattern
uv sync --locked
# Alternative: python -m pip install -e .
```

Streamlit's declared floor is 1.66.1, which is also the version `uv.lock` pins. The
sampled 1.40.0, 1.48.0 and 1.66.0 releases cannot be installed alongside the Pillow
version this project requires for decoding uploads. Lower versions are not supported.

### Configure

No API key or model service is needed. Optionally copy `.env.example` to `.env` to
configure trusted single-user history. Legacy provider environment variables are ignored.

Photos provide relative proportions; the target height in centimetres comes from you.
Optional pose landmarks may download model weights on first use; provide
`CROCHET_POSE_MODEL` for a local model file. Photos are processed on the application host.

### Data and privacy

- Uploads reach the machine hosting Streamlit. Processing stays on your own computer
  only when you host the application there; “local vision” means no LLM call.
- Local vision, manual input, and grid mode do not send photos to an LLM provider.
- Only use images you are authorized to process.
- Pattern history is disabled by default. Only trusted single-user installations may
  set `CROCHET_HISTORY_MODE=single_user` to use the server's local SQLite database.
  Saving to history also stores the brush mask and photo thumbnail on the application host.
  Shared/public deployments must keep `disabled`; history has no user authentication
  or ownership isolation. Existing databases are preserved. Share links embed compressed
  pattern data in the URL; opening one still sends the token to the host running the app,
  so links should not contain sensitive material.
- `.env`, authorized evaluation photos, evaluation outputs, and physical-trial records
  are ignored by Git by default. Always review staged files for credentials, private
  photos, and personal information.
- Public visibility is not authorization; disclaimers, credit, or "remove on notice" promises
  cannot replace permission. See the [Third-Party Content Policy](THIRD_PARTY_CONTENT_EN.md)
  and [Notice and Takedown Process](NOTICE_AND_TAKEDOWN_EN.md).

### Run the UI

```bash
uv run streamlit run app/main.py
```

### Save and reopen a pattern

Choose **Back up complete result** on a result page to save JSON.
In a fresh session, expand **Open pattern backup** under **Open existing work** in the sidebar,
upload that file, and click **Import and open pattern**. The restored pattern appears in the local Photo tab without generating
a seed pattern or enabling history. Uploads accept UTF-8 JSON up to 20 MiB; the paste
option accepts up to 2 MiB. A parameters-only JSON download is not a complete backup.

Import validates the format, stitch counts and explicit operations before replacing the
Photo result. Failed imports preserve current work, and sidebar imports leave the Manual
tab's result untouched. The import panel on each result page replaces that page's result.
To retain actual crochet progress, expand **My crochet project**, enter personal notes, choose
**Save project (with progress)**, and download the project JSON from the dialog. Projects save
completed rounds for each physical copy, notes and a pattern revision. Reopen them through
the same sidebar uploader. Save again after working: each file captures the state when Save
was clicked. Edits report affected progress resets; undo restores progress. Ordinary pattern
backups and share links omit personal notes/progress; undo history remains session-only.
Backups, share links, project files and newly created trial bundles omit the 96 px photo thumbnail
(`preview`) and the hand-corrected brush mask (`geometry.mask_review`). They can still
contain photo-derived analysis, silhouette and colour summaries.
Restored older trial bundles preserve their exact source bytes and may still contain those
fields or other original data; the interface warns if the thumbnail or mask is present.
Upload the photo again to make a new brush correction. If single-user history is enabled,
choosing **Save to history** also saves the mask and thumbnail on the application host.
Similarly named custom parts, including names ending in `copy2`, track each physical copy
independently. Bulk completion and reset affect only the selected part and preserve project notes.
For paginated patterns, **Go to next incomplete round** jumps to the selected part's first unchecked
round, including later physical copies, without changing progress. For multiple layers of
reserved-loop joins, editing a foundation clears all dependent progress regardless of record order.
Round edits retain completed work before the first changed round; part-wide or effective-gauge
changes conservatively clear that part's progress and dependent work. Use each edit control's preview button to review affected parts,
starting rounds and retained/cleared counts, then apply or cancel the preview. Preview again
after changing inputs; applying a preview uses the latest progress.

Under local edits, **Chain-join plan for legs (manual check)** records each leg's open round, stitch count and
marker, plus the bridge chain count. It calculates a join round with one single crochet per
opening stitch and on each side of each chain. View and download a count-only SVG diagram;
download the standalone plan and preview it before restoring by upload or JSON paste. Optionally select two current pattern parts to compare round
numbers, stitch counts and copy counts, with reminders for later rounds and finishing instructions.
Generating or importing a new result, applying an edit, undoing or redoing clears this tool's
inputs, preview and part selections. Download the plan first to restore it afterward; failed
operations retain the current plan.
Manually verify the openings, start and direction; the
plan does not modify the pattern and cannot be imported as a pattern or project. See the
[leg-join guide (Chinese)](docs/project-format.md#%E6%89%8B%E5%8A%A8%E8%A7%84%E5%88%92%E9%94%81%E9%92%88%E5%B9%B6%E8%85%BF).

### Crochet an attached skirt

The sidebar's attached-skirt option now identifies a body foundation round, the following
FLO reservation round, and the exact BLO range used by the skirt's first round. Body and skirt
copy counts must match. One-piece construction uses merged round numbers; resizing recomputes
the connection, and Markdown/PDF render the same record. For example, a 36-stitch foundation
at body round 11 is reserved by working round 12 into its front loops; the skirt then uses
round 11's 36 remaining back loops. Follow the generated numbers; the waist location is a
template choice requiring a physical trial. Legacy backups remain readable with a review
notice when exact references are missing. The current CrochetPARADE subset skips attached
components and reports partial export because cross-component reserved-loop joins are not implemented.
Under local edits, **Skirt-join position diagram and adjustment** shows the foundation/reservation/join sequence and
lets you preview a different foundation round. Applying restores the old reservation, creates
the new one and adjusts generated skirt shaping when waist counts differ. Custom instructions
that cannot be safely reconstructed are preserved by rejecting the edit. Download the schematic
as SVG; Markdown/PDF include the same connection sequence as a table.
Applying a new waist pins its relative position in the candidate-round sequence. You can also
choose **Preview pinning the current waist position** to pin the current round. Pattern backups and projects retain this
preference; size and structure regeneration map it to the nearest new candidate. This fraction
describes candidate order, not measured waist height. **Preview unpinning the waist position** previews a return to
automatic placement on the next regeneration, preserving current stitches and progress. Both
pinning and unpinning support undo.

### Review and runtime limits

The Photo tab uses **recognize → review → generate**. Changing the crop or mode invalidates
its recognition draft; changing target size or review fields reuses local observations.
The default active-work budget is 180 seconds (15–600 in the UI), excluding time spent
reviewing. It is checked between stages but
cannot interrupt native image processing or guarantee a hard wall-clock cutoff.
Each export has a separate 60-second cooperative budget; export timings stay in the session,
while photo-stage diagnostics travel with backups. Failed edits keep the current result.
Size and structure edits retain manual rounds, colors and notes for parts whose old and new
generated constructions agree. Changed constructions, including one-piece and skirt-join
dependencies, are recalculated. A default-gauge change recalculates parts using that default;
independently set garment gauges remain fixed, with unchanged constructions retaining manual work. If a legacy template
cannot be reproduced, regeneration replaces all parts. Preview the impact before applying;
undo can restore the previous version. See the [editing details (Chinese)](docs/project-format.md#%E5%B0%BA%E5%AF%B8%E7%BC%96%E8%BE%91%E4%B8%8E%E6%89%8B%E6%94%B9%E4%BF%9D%E7%95%99).

### Headless CLI

```bash
uv run crochet2pattern --image photo.jpg --gauge dk --out pattern.json --md pattern.md
uv run crochet2pattern --head 9 --height 18 --sphere-mode egg --out p.json
uv run crochet2pattern --mock --out demo.json
uv run crochet2pattern --batch-dir photos/ --out-dir patterns/
uv run crochet2pattern --batch-dir photos/ --out-dir patterns/ --workers 4
```

The optional `--parts` argument currently requires the Chinese part names listed by
`crochet2pattern --help`; English names are not accepted. The manual example above uses
the default parts. Noninteractive photo mode adds detected contour candidates unless
`--parts` is supplied; those candidates can be wrong and remain unreviewed. Photo mode
always uses local vision, regardless of provider environment variables. A pattern that violates stitch
arithmetic or the active gauge's shaping limit exits with code `2`. So does a head or body
whose widest round has fewer than 18 stitches; the message names the option to change.
Photo and mock modes map head ratios with the Q style by default (`--proportion-style q`);
use `balanced`, or `photo` to keep the photo ratio.
`--gauge custom` requires both `--stitches` (6–40 per 10cm) and `--rows` (8–50 per 10cm),
with finite values. Invalid custom density exits with code `2` before generation or output
changes, including batch-directory creation; it does not clamp or use another preset.

Batch mode checks every planned destination against all input images and other outputs,
including path aliases, before starting workers. Conflicts reject the batch with code `1`;
normal per-image processing failures still allow the other images to run. `--workers` accepts
1–4 and defaults to **1**, changed from the previous fixed four workers to limit overlapping
decodes. Explicit `--workers 4` restores that concurrency level. See the
[decode-memory measurements](docs/image-memory.md) for the measured scope and reproduction.

### Optional extras

```bash
python -m pip install -e '.[pdf]'   # PDF export
python -m pip install -e '.[pose]'  # pose landmarks; Python 3.11–3.12 only
```

On Linux, install the packages that provide `libEGL.so.1` and `libGLESv2.so.2` (for
example `libegl1` and `libgles2` on Ubuntu) before using pose landmarks. The application
falls back to template spans when either native library is unavailable.

Install the optional pose extra in a separate virtual environment. MediaPipe requires
`opencv-contrib-python`, while the base application requires `opencv-python-headless`;
both packages share the `cv2` namespace. Both are constrained to OpenCV 4.x, but this
does **not** remove the overlap: [OpenCV recommends installing only one distribution](https://pypi.org/project/opencv-contrib-python/).
Installing, upgrading or removing either package can therefore break the other. If that
happens, recreate the environment; omit the pose extra to use the normal fallback.

### Docker

```bash
docker build -t crochet-photo2pattern .
docker run -p 8501:8501 crochet-photo2pattern
```

### Tests

```bash
uv sync --locked --extra dev
uv run --locked --extra dev ruff check .
uv run --locked --extra dev pytest tests/ -v
```

GitHub Actions runs the locked core suite on Python 3.11, 3.12, 3.13, and 3.14, plus
separate PDF, pose, wheel, coverage, and dependency-security checks.

## Authorized real-photo evaluation

The evaluation command records per-image copyright evidence, subject authorization,
purpose approval, SHA-256, and scene tags. It runs only local vision and does not send
evaluation photos to an LLM provider:

```bash
uv run crochet2pattern-eval --dataset eval_data/release-01 \
  --out eval_outputs/release-01.json
```

See the [Authorized Real-Photo Evaluation Protocol](docs/evaluation.en.md). Evaluation
photos and reports are ignored by Git, and passing software metrics still does not prove
physical crochetability.

## Physical-trial loop

Use **Physical trial record** on a result page to enter swatch/yarn details, measured dimensions,
usage and scoped timing, then save and download a ZIP with its original pattern. Reopen it
through **Open trial bundle** under the sidebar's **Open existing work** without generating a seed result. Live pattern edits do
not rebind existing measurements. Downloads reflect the last successful save; trial bundles
and crochet projects are separate. Their `*.trial.json` files work with the CLI below.
Save partial measurements as drafts and resume them later; required measurements are checked
when marking complete. Returning to draft retains observations, while incomplete data stays out
of finished-item comparisons and calibration. ZIP bundles with partial drafts require this version to restore.
Undo/redo saved records restores both the form and download; unsaved input blocks switching and
is retained. History is session-only, limited to eight snapshots and 2 MiB combined, and omitted from ZIPs.
The panel compares saved measurements with the source pattern. After saving a measured swatch,
use **Preview recalculation using measured gauge** to review new stitch counts and progress impact at unchanged target
dimensions. Regeneration retains pinned waist placement, supports undo, and leaves trial evidence
unchanged. Affected parts replace manual round edits and clear progress for review when their
effective gauge changes; separately set garment gauges retain their settings.
Full-project timing is not treated as comparable to the original round-crochet baseline.

Trial records currently support one shared swatch. Patterns with garment gauges differing
from the default must use crochet projects to save their work; new trial creation is disabled
in the UI and rejected by the CLI. An explicit garment gauge equal to the default is allowed.
Weighed yarn swatches keep their recorded gauge when the default changes; only matching parts
use that weight, while other parts use the existing heuristic. The same ball label still applies
to all colors. Old weighed swatches without a recorded gauge retain their raw data and use
heuristic estimates until their density is explicitly confirmed. See the
[weighed-swatch guide (Chinese)](docs/project-format.md#%E5%AE%9E%E6%B5%8B%E8%AF%95%E7%89%87%E5%85%8B%E9%87%8D%E4%B8%8E%E6%9D%A5%E6%BA%90%E5%AF%86%E5%BA%A6).

Create a trial record tied to the exact pattern SHA-256, record actual gauge, dimensions,
yarn, and active time, then generate conservative calibration candidates:

```bash
uv run crochet2pattern-trials init --pattern pattern.json \
  --trial-id classic-001 --maker-id maker-a --cohort calibration \
  --out trial_data/classic-001.trial.json
uv run crochet2pattern-trials analyze --records trial_data \
  --out trial_outputs/baseline.json
```

Curated external evidence can be attached only as non-calibrating context:

```bash
uv run crochet2pattern-trials external-report --curated \
  --out trial_outputs/external-context.json
```

See [Physical Trial Records and Calibration](docs/physical-trials.en.md).

## Processing flow

```text
photo → geometric/semantic observations → user target size → part structure
      → crochet parameters → deterministic validation → user corrections/exports
```

See [Processing Flow](docs/flow.en.md).

## Repository layout

```text
CrochetPhoto2Pattern/
├── app/
│   ├── main.py              # Streamlit entry point
│   ├── cli.py               # headless pattern generator
│   ├── evaluation.py        # authorized-photo evaluation
│   ├── trials.py            # physical-trial records and analysis
│   ├── schemas.py           # Pydantic contracts
│   ├── models/              # vision, geometry, sizing, pattern generation, validation
│   ├── services/            # Streamlit-free regeneration, import and progress logic
│   ├── ui/                  # Streamlit tabs, renderers and upload helpers
│   ├── utils/               # image decoding, history, and exporters
│   └── data/                # curated, non-calibrating external evidence
├── tests/
├── docs/
├── pyproject.toml
└── uv.lock
```

## Current limitations

- A single photo cannot reliably recover the back, depth, hidden attachments, or absolute scale.
- Template geometry is explicit but inferred; it is not a measured 3D mesh.
- Local vision can degrade on seated, occluded, close-up, multi-person, or low-contrast images.
- Yarn weight and time constants do not yet have a local independent physical-trial baseline.
- Multi-view fusion, cross-device history, full internationalization, and GPU 3D
  reconstruction are not implemented.

## Documentation

The bilingual documentation index is at [docs/README.md](docs/README.md). Historical audit
snapshots remain in their original Chinese because they are immutable records of earlier
review rounds, not current operating instructions.

## License and contributing

[MIT](LICENSE). Read the [Contributing Guide](CONTRIBUTING_EN.md) before opening a pull
request. Report security issues privately according to the [Security Policy](SECURITY_EN.md).
