# Silkscreen adapter contract

Use this contract when the editable design is not KiCad.

## Required inputs

- editable board source and project/rules files;
- board outline, holes, slots, keepouts, and component placement;
- front/back silk, mask, paste, copper, courtyard, fabrication, and assembly
  layers;
- component references, values, polarity/pin-1 marks, text transforms, and
  stable item identifiers;
- native DRC output and render/export commands.

## Normalized finding

```json
{
  "type": "silk_overlap | silk_over_copper | silk_edge_clearance | unreadable_after_assembly",
  "side": "front | back",
  "item_id": "stable native identifier",
  "item_kind": "reference-text | critical-mark | footprint-graphic | user-graphic",
  "owner_ref": "U1",
  "position_mm": [10.0, 20.0],
  "conflicts": ["pad U1.3"],
  "evidence": ["native-drc-id", "zoom-render.png"]
}
```

## Required edit operations

An adapter may implement only the operations its EDA safely supports:

- move or rotate text;
- resize text within an approved minimum;
- edit a footprint graphic at source and update instances;
- move a user graphic as a group;
- mark an intentional edge condition for user review.

Every edit must emit an exact before/after record. Hiding, deleting, moving a
footprint, or changing copper/mask is not an automatic silk operation.

## Required verification

1. Save to a new candidate with its paired project/rules files.
2. Rerun native DRC.
3. Prove component transforms, pads/nets, copper, mask, paste, outline, holes,
   slots, keepouts, and zones are unchanged.
4. Export front/back manufacturing plots.
5. Render the assembled board from both sides and inspect dense areas.
6. Emit PASS, USER_REVIEW, or BLOCKED with exact unresolved identifiers.

## EDA routing

- **KiCad:** use the bundled scripts and `kicad-cli`/bundled Python.
- **Altium Designer:** use PCB Rules/Violations plus PCB Inspector or scripts;
  compare PCB documents and output jobs.
- **Eagle/Fusion Electronics:** use DRC and ULP/API text transforms; compare
  board XML and CAM outputs.
- **EasyEDA:** use native DRC and editable PCB JSON/project operations; verify
  with exported Gerbers and assembly views.
- **Gerber-only:** audit and annotate only. Request editable source for fixes.
