---
name: engineering-promo-artwork
description: Turn real engineering artifacts into trustworthy promotional dashboards, social images, demos, and short movies. Use when Codex must present schematics, PCB layouts, CAD, test evidence, manufacturing previews, or staged technical workflows without replacing engineering truth with generated imagery; when visual overlap, legibility, provenance, exact text, playback, or iterative feedback must be audited.
---

# Engineering promo artwork

Create attractive media while preserving the distinction between presentation
and technical evidence. Generated artwork may explain or frame a design; it
must not impersonate a schematic, PCB, test result, quote, or approval record.

## Output contract

Keep working artifacts under `.pcba-workflow/promo/` unless the project names
another directory. Preserve:

- an inventory of source artifacts with hashes and usage rights;
- the exact generation/edit prompts and referenced inputs;
- a storyboard or dashboard-content specification;
- deterministic overlays for critical text, numbers, labels, and branding;
- rendered review frames or a contact sheet;
- the final export plus codec/dimension/duration metadata;
- a manifest tying the output to its sources;
- an iteration ledger produced by `scripts/score_iteration.py`.

Mark concept UI and simulated states as concept material. Never present them as
an implemented product or a passed engineering gate.

## 1. Establish the truth boundary

Inventory the real artifacts before designing. Classify each source as:

1. `engineering-evidence` — native schematic/layout/CAD, measured result,
   manufacturing preview, gate report, or signed approval;
2. `presentation-reference` — prior artwork, brand reference, or UI direction;
3. `generated-concept` — illustrative material that cannot prove engineering;
4. `private` — account, address, order, cookie, credential, or customer data
   that must be cropped, blurred, redacted, or omitted.

Prefer native exports and current hashes. Do not redraw real engineering
evidence merely to make it prettier. When an image generator is useful, pass
real artifacts as references and constrain their role to thumbnails, framing,
or visual direction.

## 2. Plan one communicative story

Write the audience, desired feedback, medium, aspect ratio, duration, and one
sentence of intended takeaway. Build the smallest sequence that proves it.

For a staged engineering workflow, a reliable pattern is:

`problem -> transformation -> evidence -> human gate -> feedback request`

Do not turn every available artifact into a scene. Each frame must advance the
claim and clearly distinguish completed, pending, blocked, and user-review
states.

## 3. Generate the presentation layer

Use image generation for composition, atmosphere, decorative backgrounds,
illustration, and rapid UI exploration. Use deterministic tools for exact
copy, stage names, technical values, dimensions, hashes, and legal text.

Preserve recognizable source geometry when using real schematics, boards, or
screenshots. If a generated thumbnail is only suggestive, label it as concept
and also show or link the real artifact elsewhere in the piece.

Avoid generic circuit imagery when a real artifact exists. Avoid fake company
logos, invented measurements, fabricated pass states, excessive glow, tiny
data walls, and decorative traces that can be mistaken for real routing.

## 4. Run visual QA before completion

Read [references/review-rubric.md](references/review-rubric.md). Inspect the
entire composition and every dense region at useful zoom. For multi-scene work,
render a contact sheet before the final export.

The visual gate must check:

- overlaps, clipping, unsafe margins, and unintended crops;
- hierarchy, reading order, contrast, and text legibility;
- exact required text and consistent terminology;
- faithful use of real artifacts and clear concept labels;
- continuity of stage state, geometry, colors, and branding;
- privacy and licensing;
- final-frame call to action and requested feedback.

Machine validation cannot replace this pass. Visual plausibility cannot replace
source and provenance validation.

## 5. Verify the exported media

For stills, verify dimensions, color mode, transparency, and that the saved
file matches the reviewed render. For movies, inspect beginning, transitions,
dense scenes, and ending; then run a full decode check and confirm video/audio
streams, duration, frame rate, loudness, and browser-friendly codecs.

Use H.264 plus AAC for a broadly compatible review copy unless the destination
requires another format. Retain a higher-quality master when appropriate.

## 6. Iterate and improve the skill

Use this loop for every meaningful candidate:

`baseline -> named candidate -> machine check -> visual check -> evidence -> score -> promote or reject`

Record the result in the project, not in the installed skill:

```powershell
python <skill-dir>\scripts\score_iteration.py `
  --id dashboard-v2 --method real-artifact-dashboard `
  --outcome accepted --improvements 4 --regressions 0 `
  --hard-regressions 0 --machine-check pass --visual-check pass `
  --user-review pending --evidence .pcba-workflow\promo\contact-sheet.png `
  --replayable --notes "Readable gates; exact text overlaid deterministically"
```

Positive scores require measured improvement and no hard regression. A visual
failure, source/provenance drift, privacy leak, falsely presented technical
state, corrupt export, no-change run, or timeout must not rank as a successful
method. `USER_REVIEW` remains neutral until the user accepts or rejects it.

Prefer the highest-scoring applicable method on the next task. Do not repeat a
negative method unless its conditions materially changed. Promote a finding
into this skill only after it is replayable on two distinct artifacts or is
required by an authoritative standard. Keep promoted guidance generic and cite
its evidence; retain project-specific names and numbers in the project ledger.

## Release gate

Mark the deliverable PASS only when source/provenance checks, visual QA, export
validation, privacy/licensing review, and every requested exact-content check
pass. If subjective approval is still needed, return `USER_REVIEW` with the
review image or movie immediately accessible.
