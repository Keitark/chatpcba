# Usage guide

ChatPCBA skills are selected from the task you ask Codex to perform. You can
name a skill explicitly when you want a tightly bounded workflow.

## Start from an idea

```text
Use chatpcba:plan-electronic-product. Turn this idea into a product brief and
architecture. Keep unknowns explicit and stop before schematic design.
```

Expected result: requirements, interfaces, operating states, risks, open
decisions, and a clear next gate.

## Review a circuit

```text
Use chatpcba:design-and-review-circuit to audit this native KiCad schematic.
Do not change the PCB. Separate confirmed defects from unverified concerns.
```

Expected result: architecture-led findings covering power, startup, logic
domains, protection, component roles, and evidence still required.

## Find available or cheaper LCSC parts

```text
Use chatpcba:qualify-pcba-sourcing. Check current LCSC/JLCPCB stock and total
assembled cost for this BOM at 5, 25, and 100 boards. Propose alternatives,
but do not modify the design or sourcing lock without approval.
```

Alternates are classified as:

- `exact-drop-in`: required pin semantics and physical fit are identical.
- `bounded-design-change`: a reviewed local circuit, passive, footprint, or
  firmware change is required.
- `redesign-required`: broader power, timing, routing, or mechanical work is
  required.
- `reject`: a required property or evidence gate fails.

The workflow compares total assembled cost, not unit price alone. MOQ, setup,
feeder, extended-part, and attrition costs are included.

## Humanize a schematic

```text
Use chatpcba:schematic-humanizer. Create a readable working revision with
visible native pin-to-wire-to-component paths. Prove exact connectivity against
the authoritative schematic and leave final acceptance at USER_REVIEW.
```

A pretty PDF or ERC result by itself is not connectivity parity.

## Review PCB layout

```text
Use chatpcba:pcb-layout-review. Audit placement and routing without replacing
the authoritative board. Run native DRC/connectivity checks and render the
candidate for visual review.
```

## Build a manufacturing release

```text
Use chatpcba:release-pcba-fabrication. Freeze one verified revision and build a
vendor-neutral Gerber, drill, BOM, CPL, drawing, constraints, and hash manifest
release. Do not place an order.
```

## Review a JLCPCB order

```text
Use chatpcba:operate-jlcpcb-order. Upload the frozen release, check component
matches and the full top/bottom placement preview, report the complete quote,
and stop immediately before final submit.
```

The workflow keeps four approvals separate:

1. Design-critical component matching or substitution.
2. Assembly placement preview.
3. Final price and shipping address.
4. Submission and payment.

Approval at one gate never grants another.

## Run the full program

```text
Use chatpcba:manage-pcba-program to inventory this project and propose the next
evidence-gated stage. Do not advance locked stages or approve a human gate.
```

Project evidence belongs in the project-local `.pcba-workflow` directory, not
in the installed plugin.
