---
name: silkscreen-cleanup
description: Audit and correct PCB silkscreen readability and manufacturability across KiCad and other EDA tools. Use when reference designators, polarity marks, component outlines, labels, logos, or other silk graphics overlap pads, exposed copper, board edges, component bodies, courtyards, or each other; when DRC reports silk_overlap, silk_over_copper, or silk_edge_clearance; or before fabrication/PCBA release when top and bottom visual inspection is required.
---

# Silkscreen cleanup

Make silkscreen readable after assembly without changing the circuit, copper,
placement, board outline, or manufacturing intent. Treat automated DRC and
rendered visual review as independent gates.

## Output contract

Keep artifacts under `.pcba-workflow/silkscreen/` unless the project defines a
different workflow directory:

- `baseline-audit.json` and `baseline-audit.md`
- a new candidate design file plus its paired rules/project file
- `changes.json` with every moved, rotated, resized, hidden, or edited item
- `final-audit.json`
- front/back 2D manufacturing plots and top/bottom 3D renders
- `review.md` listing PASS, unresolved items, and evidenced waivers

Never overwrite the only source design. Preserve the native EDA source and
create a named candidate before correction.

## 1. Select the adapter

Use a native editable adapter when available. The bundled KiCad adapter is the
reference implementation. For Altium, Eagle/Fusion, EasyEDA, or another EDA,
read [references/adapter-contract.md](references/adapter-contract.md) and map
the same audit, edit, diff, and render operations to that tool.

If only Gerbers or images are available, perform audit and visual annotation
only. Do not claim an automatic source correction without an editable design.

## 2. Lock the baseline

Record hashes of the design and its rules/project files. Capture:

- all footprint transforms and pad nets;
- Edge.Cuts/board outline, holes, slots, and keepouts;
- copper, mask, paste, and zone definitions;
- every visible silk item UUID, text, layer, position, angle, size, and stroke;
- the current non-silkscreen DRC type/count multiset.

Render both sides before editing. Inspect dense areas at high zoom; a clean DRC
does not prove that references remain readable after components are fitted.

## 3. Audit and classify

Classify every finding as one of:

1. `reference-text` — usually safe to move or rotate;
2. `critical-mark` — polarity, pin 1, diode/LED direction, connector side, or
   switch state; preserve meaning and proximity;
3. `footprint-graphic` — edit the footprint source or local footprint geometry;
4. `user-graphic` — label, logo, revision, or instructions;
5. `intentional-edge-geometry` — connector/body outline intentionally crossing
   an edge; allow only with a visual, mechanical, and fabrication explanation;
6. `ambiguous` — stop and request review before hiding or deleting it.

For KiCad, run:

```powershell
python <skill-dir>\scripts\kicad_silk_audit.py board.kicad_pcb `
  --report-json .pcba-workflow\silkscreen\baseline-audit.json `
  --report-md .pcba-workflow\silkscreen\baseline-audit.md
```

The audit normalizes `silk_overlap`, `silk_over_copper`, and
`silk_edge_clearance` findings by UUID.

## 4. Correct reference fields conservatively

Prefer, in order:

1. move the reference near its component, outside pads and courtyard;
2. rotate 90 degrees when it improves packing and reading direction;
3. move a little farther while keeping association obvious;
4. reduce text only to the project/fabricator-approved minimum;
5. use a remote reference plus a leader only when dense placement leaves no
   local site;
6. hide a reference only when an assembly drawing or explicit review preserves
   identification.

Never delete or obscure a critical mark to make DRC clean. Do not move
footprints, pads, copper, mask openings, or board edges as a silk fix.

For KiCad, run the relocator with KiCad's bundled Python:

```powershell
$kicadPython = Join-Path $env:ProgramFiles "KiCad\10.0\bin\python.exe"
& $kicadPython `
  <skill-dir>\scripts\kicad_reference_relocator.py board.kicad_pcb `
  --output candidate.kicad_pcb --report changes.json `
  --allow-rotate --allow-shrink --min-text-height 0.8
```

The script copies the paired `.kicad_pro`, moves only violating reference
fields, and rejects candidates whose non-silkscreen DRC counts change. It is a
conservative first pass: unresolved footprint graphics and cramped labels must
continue through the manual correction loop.

Keep search radius modest. A very wide all-board search can be slow and may
place a label too far from its component; prefer a deliberate manual site or a
leader for unresolved dense areas.

## 5. Repair footprint and user graphics

Edit footprint graphics at their source when the same package will recur.
Preserve pin-1 and polarity semantics. For connector outlines that represent a
body overhang, trim only the portion that creates an unreadable or
unmanufacturable print; do not change pads or mechanical placement.

Move board labels and logos as functional groups. Keep text upright from the
normal assembly viewing direction, use consistent reference orientation within
each region, and retain sufficient stroke width and character height for the
selected fabricator.

## 6. Verify visually and electrically

Rerun native DRC and the normalized audit. Compare the complete baseline lock.
Reject a candidate if any footprint transform, pad net, copper, mask, paste,
outline, hole, slot, keepout, zone definition, or non-silkscreen DRC count
changes.

Produce and inspect:

- front and back silk+mask+copper manufacturing plots;
- top and bottom 3D renders from the saved candidate and paired project;
- zoomed images of every dense or previously violating region.

Check that every critical component can still be identified after assembly,
all polarity/pin-1 marks are visible and unambiguous, no text crosses a board
notch or exposed finger, and no overlapping labels remain visually.

## Evidence-driven improvement loop

Treat each automatic or manual cleanup pass as a named candidate:

`baseline -> candidate -> normalized audit -> rendered visual review -> score`

Record the outcome in the project rather than mutating the installed skill:

```powershell
python <skill-dir>\scripts\score_iteration.py `
  --id top-silk-pass-2 --method local-reference-relocation `
  --outcome accepted --improvements 8 --regressions 0 `
  --hard-regressions 0 --machine-check pass --visual-check pass `
  --user-review not-required --evidence .pcba-workflow\silkscreen\review.md `
  --replayable --notes "Removed eight conflicts without geometry drift"
```

Count verified removals of overlap, copper, edge, association, or readability
findings as improvements. Count new visual defects as regressions. Treat any
non-silkscreen DRC change, footprint/copper/mask/paste/outline drift, lost or
ambiguous critical mark, unreviewed hidden reference, privacy leak, or failed
required render as a hard regression that cannot be offset by cleaner-looking
silk.

Prefer high-scoring replayable techniques in later passes and do not repeat a
negative method without a material condition change. Promote a lesson into the
skill only after two accepted replayable examples on distinct layouts or one
authoritative fabrication requirement; keep board-specific coordinates and
exceptions in the project ledger.

## Release gate

Pass only when:

- unwaived `silk_overlap` = 0;
- unwaived `silk_over_copper` = 0;
- `silk_edge_clearance` = 0 or every item has explicit intentional-edge
  evidence;
- no critical mark is lost or detached from its component;
- non-silkscreen DRC and all locked geometry are unchanged;
- both-side manufacturing plots and 3D renders pass visual review.

Record unresolved or intentional items as `USER_REVIEW`; never silently call
them PASS.
