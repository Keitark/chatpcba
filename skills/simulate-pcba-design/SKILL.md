---
name: simulate-pcba-design
description: Run evidence-backed electrical simulation before PCB layout and extracted-interconnect simulation after layout. Use for SPICE, ngspice, Xyce, IBIS, transmission-line, parasitic, power-integrity, signal-integrity, EasyEDA simulation handoff, KiCad simulation, model qualification, pre/post-layout comparison, or simulation stage-gate work.
---

# Simulate PCBA Design

Treat simulation as bounded evidence, not proof that a board is correct. Preserve native schematics, PCB files, model files, testbenches, commands, measurements, plots, logs, and hashes.

Read [references/backends.md](references/backends.md) when choosing a simulator or accepting an EasyEDA project. Run `scripts/detect_backends.py` before promising a local backend.

## Select the fidelity

Use the cheapest model that can answer the engineering question:

1. **Circuit SPICE** — power entry, regulators, reset/boot, analog filters, protection, current limits, bias, switching edges, and component tolerances.
2. **Lumped extracted RLC** — short low-speed traces, power drops, via/connector resistance, and decoupling loops.
3. **Transmission line + IBIS** — digital edges whose flight time is not negligible, reflections, termination, crosstalk, and receiver margins.
4. **3D EM** — antennas, RF structures, coupled lines, discontinuities, or geometry that a circuit approximation cannot justify.

Do not simulate an MCU, FPGA, RAM, or protocol as transistor-level SPICE. Replace it with sources, loads, behavioral blocks, or IBIS models that answer a named question.

## Pre-layout gate

1. State every question, stimulus, expected range, pass threshold, and required model.
2. Lock model provenance, version, pin mapping, license, temperature range, and SHA-256.
3. Export or write a deterministic SPICE netlist and testbench.
4. Run DC operating point, transient, AC/noise, and corner or parameter sweeps only where relevant.
5. Check convergence settings without hiding instability.
6. Compare measurements to requirements, not to an attractive waveform.
7. Render the important waveforms and visually inspect scale, clipping, startup, overshoot, and settling.
8. Return `BLOCKED` when a design-critical part lacks a credible model or the testbench cannot answer the question.

The gate may pass only when design-critical questions are answered or explicitly accepted for later physical validation.

## Post-layout gate

Reuse the pre-layout testbench, sources, device models, and measurement names. Change only the interconnect representation.

1. Verify the PCB revision and stackup used for extraction.
2. Identify critical nets from edge rate, loop area, return path, current, impedance target, and topology—not clock frequency alone.
3. Extract each selected trace as lumped RLC, transmission line, Touchstone, or EM geometry with declared assumptions.
4. Include connectors, vias, plane transitions, reference discontinuities, and loads when material.
5. Rerun the locked measurements and produce a pre/post delta.
6. Fail hard for missing return paths, unmodeled reference changes, excessive voltage drop, unstable power delivery, or threshold/timing margin violations.
7. Keep DRC, connectivity, placement, polarity, thermal, and manufacturing review as independent gates.

## Backend policy

- Use standalone **ngspice** as the default batch engine.
- Use KiCad's embedded ngspice for interactive debug, but retain an exported netlist and reproducible command for evidence.
- Use **Xyce** as an optional second engine for large networks or solver cross-checks; do not assume complete netlist compatibility.
- Use **Qucs-S** only as an optional GUI over supported engines.
- Treat **EasyEDA** as an EDA/import adapter. Export and hash the SPICE netlist and models; do not make a browser session the only simulation record.
- Use **openEMS** or an equivalent EM solver only for nets whose geometry requires it.

## Required artifacts

Write under `.pcba-workflow/simulation/<pre-layout|post-layout>/`:

- `simulation-plan.yaml`
- `model-lock.csv`
- `testbench.spice`
- `run-manifest.json`
- `measurements.csv`
- `simulation-review.md`
- simulator log and important waveform/plot files

Post-layout also requires:

- `interconnect-extraction.json`
- extracted SPICE/Touchstone/EM input
- `pre-post-delta.json`

The manifest must record source revision, backend/version, command, inputs and SHA-256 hashes, analyses, convergence status, thresholds, outputs, and unresolved coverage.

## Status

- `PASS`: all required measurements pass with credible models and no hidden convergence or coverage failure.
- `USER_REVIEW`: technically complete evidence needs an explicit engineering decision.
- `BLOCKED`: missing/invalid model, failed threshold, non-convergence, stale extraction, mixed revision, or unmodeled critical behavior.

Never turn a missing model into a zero-valued component. Never accept a changed schematic, footprint, stackup, routing, termination, connector, or model without invalidating affected simulation evidence.
