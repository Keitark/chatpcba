# Visual audit checklist / 目視監査チェックリスト

This checklist is mandatory after every meaningful schematic rearrangement and
again after adding comments or layout guidance. Passing ERC does not pass the
visual audit.

このチェックリストは、回路図の再配置後と注記追加後に必ず実施する。ERC
が合格しても、目視監査の代わりにはならない。

## Routing and buses / 配線とバス

- Do not maximize wire count, but every interface endpoint must visibly leave
  its component pin through a native wire into a bus entry, bus trunk, directly
  connected intermediate part, or explicitly anchored functional-group
  boundary. A matched label may continue a genuinely long or cross-sheet path
  only after that visible endpoint connection. Detached arrows, label islands,
  and legends that do not touch both endpoint groups fail.
- Split large MCU, FPGA, SoC, connector, and memory pin fields into native
  functional units or clearly bounded functional pin groups when this can be
  done without duplicating pins or changing connectivity. Place each group
  beside the served interface.
- The rendered path must show relevant series resistors, termination,
  protection, level translation, magnetics, muxes, and connectors in order.
- If a reviewer requests ordinary wires, or a bus causes an ERC/net conflict,
  replace that local presentation with separately routed scalar wires. A blue
  display bus that only groups same-named labels is not an acceptable fallback.
- Keep every bus spine outside symbol bodies, values, references, notes, and
  unrelated labels. Large MCUs and modules need extra clearance.
- Never place two different bus spines collinearly on top of one another.
- Avoid wire-through-pin paths that can look connected or create accidental
  connectivity. Make branches and junctions explicit.
- Use the native grid and snap bus entries to it. Keep entry pitch and direction
  consistent.
- In tools where wires are two-point segments, emit a separate segment for each
  bend. Split bus backbones at T-tap endpoints when the format requires explicit
  junction geometry.
- Move pulls, termination parts, decouplers, and interface passives near the
  circuit they support when this makes the function readable.
- For every multi-signal interface, audit the rendered page without consulting
  the raw netlist: locate source and destination; identify direction and driver;
  name protocol/function and signal classes; identify bus width/member ranges,
  clocks/strobes and differential groups where applicable; and follow every
  off-page continuation. Also trace the geometry from each endpoint pin group
  through every relevant intermediate component to the destination group. Any
  `NO` or `UNKNOWN` blocks visual acceptance.

- 配線本数を増やすことを目標にしない。近接関係は実配線で示し、長い迂回
  配線がスパゲッティ化する場合は対応ラベルを使う。
- バス幹線を部品、値、リファレンス、注記の下へ通さない。異なるバスを
  同一直線上で重ねず、T 分岐と接続点を明確にする。
- グリッドとスナップを使い、バスエントリの間隔と方向を統一する。

## Full-page inspection / 全体確認

Render every page to PNG at a resolution where pin labels remain readable.
Inspect:

- dominant left-to-right signal flow;
- functional grouping and sheet titles;
- apparent floating connectors, MCU support logic, power chains, and controls;
- long loops, excessive labels, clipped text, title-block collisions, and empty
  areas that hide a broken flow;
- each page edge and every cross-sheet endpoint.

全ページをピン名が読める解像度で PNG 化し、信号方向、機能グループ、
見た目上の未接続、長い迂回、ラベル過多、文字切れ、ページ端を確認する。

## Dense-area crops / 高密度部分

Inspect enlarged crops around:

- large MCUs, FPGAs, modules, and memories;
- USB, Ethernet, RF, clock, and external connectors;
- bus entries and places where multiple spines pass;
- power OR-ing, regulators, reset/boot, glue logic, and ownership controls;
- any area changed after the previous render.

大規模 IC、メモリ、外部インターフェース、バスエントリ、電源、リセット、
制御回路、直前に変更した場所を拡大して確認する。

## Annotation gate / 注記の合格条件

After comments or layout callouts are added, render again. Reject the result if
any note hides a wire, bus, pin, reference, value, or functional heading; if a
URL is clipped; if the callout interrupts the visual signal path; or if the
annotation density makes the sheet harder to scan. Move detailed tables and full
links into a companion document and leave only concise pointers on-sheet.

注記追加後は必ず再レンダリングする。注記が配線、バス、ピン、部品名、
見出しを隠す場合、URL が切れる場合、信号経路を遮る場合、情報過多で読みに
くくなる場合は不合格。詳細表と完全な URL は別文書へ移す。

## Acceptance / 完了条件

Completion requires all of the following:

1. Full-page inspection passed for every sheet.
2. Dense crops passed for every relevant interface and edited region.
3. No visible overlap, ambiguous junction, or apparent floating local function.
4. Connectivity comparison and ERC/lint also pass independently.
5. Final snapshots are shown or linked in the completion report.
6. Every declared multi-signal interface passes the rendered semantic
   traceability audit; label-only islands, detached arrows, and page-top flow
   notes do not pass.
7. Every declared interface passes the endpoint-anchored visual-connectivity
   audit and shows its complete intermediate-component chain.

全シート全体、高密度部分、重なり、接続の見え方、接続比較、ERC、最終画像
のすべてが合格して初めて完了とする。
