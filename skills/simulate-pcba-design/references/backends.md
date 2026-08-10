# Backend selection

## Default stack

| Layer | Preferred backend | Why |
|---|---|---|
| Native schematic | KiCad or EasyEDA adapter | Preserve the user's source format. |
| Batch circuit simulation | ngspice | Open, scriptable, widely compatible, and used by KiCad and EasyEDA simulation flows. |
| Large circuit cross-check | Xyce | Parallel SPICE-compatible engine; syntax and model compatibility must be verified. |
| Optional desktop GUI | KiCad Simulator or Qucs-S | Useful for interactive debugging; not the sole evidence record. |
| Digital I/O integrity | ngspice/KiCad with IBIS and transmission lines | Model driver/receiver behavior without transistor-level IC models. |
| RF/antenna/coupled geometry | openEMS | 3D FDTD EM solver; run only for selected critical structures. |

## EasyEDA boundary

EasyEDA Standard can simulate simple analog schematics with ngspice, but its official documentation says simulation is not the product's main target and that many MCU, FPGA, RAM, serial-interface, and IBIS use cases are impractical. EasyEDA Pro does not expose the Standard simulation mode.

Accept EasyEDA source by:

1. exporting source JSON and a SPICE netlist;
2. collecting referenced model files;
3. reconciling symbol pins to SPICE subcircuit pins;
4. hashing the export and models;
5. running the same project-local batch contract used for KiCad.

Do not require a user to redraw an EasyEDA project in KiCad just to simulate it. Do not treat EasyEDA's browser waveform view as the durable result.

## Post-layout selection

Choose from electrical length and geometry:

- Lumped RLC when the interconnect delay is small relative to the relevant edge and coupling is negligible.
- Lossless/lossy transmission-line models when reflections or delay matter.
- IBIS when receiver thresholds and driver behavior matter and a credible vendor model exists.
- Touchstone when measured or extracted multiport data exists.
- openEMS when field geometry, antenna behavior, coupling, or discontinuities dominate.

Record why the selected fidelity is sufficient. A low clock frequency does not excuse a fast output edge.

## Primary references

- KiCad 10 simulator and SPICE export: https://docs.kicad.org/10.0/en/eeschema/eeschema.html and https://docs.kicad.org/10.0/en/cli/cli.html
- ngspice manual: https://ngspice.sourceforge.io/docs/ngspice-manual.pdf
- EasyEDA simulation introduction and limitations: https://docs.easyeda.com/en/Simulation/Chapter1-Introduction/ and https://docs.easyeda.com/en/FAQ/Simulation/
- Qucs-S backend selection: https://qucs-s-help.readthedocs.io/en/latest/overview/choosing-a-sim-backend.html
- Xyce: https://xyce.sandia.gov/
- openEMS: https://docs.openems.de/
- IBIS: https://ibis.org/about/
