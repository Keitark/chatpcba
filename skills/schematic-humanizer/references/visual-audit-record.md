# Schematic visual-audit record

Write UTF-8 JSON to `.pcba-workflow/schematic-visual-audit.json`:

```json
{
  "schema": "schematic-visual-audit-v1",
  "status": "PASS|BLOCKED|USER_REVIEW",
  "source_type": "",
  "adapter": "",
  "authoritative_sources": [],
  "baseline_connectivity": "",
  "final_connectivity": "",
  "connectivity_result": "PASS|BLOCKED|UNVERIFIABLE",
  "erc_or_lint": {"before": "", "after": ""},
  "protected_artifacts_unchanged": false,
  "sheets": [{"name": "", "full_page_render": "", "status": "PASS|BLOCKED"}],
  "dense_crops": [{"region": "", "render": "", "status": "PASS|BLOCKED"}],
  "interfaces": [{
    "name": "",
    "render": "",
    "source_destination": "PASS|BLOCKED|UNKNOWN",
    "direction_driver": "PASS|BLOCKED|UNKNOWN",
    "protocol_signal_classes": "PASS|BLOCKED|UNKNOWN",
    "width_clock_differential_groups": "PASS|BLOCKED|UNKNOWN",
    "off_page_continuation": "PASS|BLOCKED|UNKNOWN",
    "functional_pin_grouping": "PASS|BLOCKED|UNKNOWN",
    "endpoint_anchored_path": "PASS|BLOCKED|UNKNOWN",
    "intermediate_chain_visible": "PASS|BLOCKED|UNKNOWN",
    "evidence": ""
  }],
  "remaining_limitations": [],
  "final_snapshot": ""
}
```

Every sheet and relevant dense crop needs a row. `UNVERIFIABLE` means the input
cannot supply trusted connectivity; it never means PASS.

Also write `.pcba-workflow/bus-semantic-audit.json` with the same `interfaces`
rows and an overall `PASS|BLOCKED` status. Overall PASS requires every
applicable interface field to be PASS. A label-only presentation cannot be
waived as a limitation when the rendered page does not communicate the bus.

Also write `.pcba-workflow/visual-connectivity-audit.json`. For every interface,
record the source component and pin group, destination component and pin group,
native wire/bus-entry geometry, every intermediate component in drawn order,
off-page ports, and the render used as evidence. Detached arrows, prose-only
descriptions, and matching labels without visible endpoint anchoring are
`BLOCKED`.
