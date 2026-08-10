#!/usr/bin/env python3
"""Move violating KiCad footprint references onto conservative clear sites.

Run this with KiCad's bundled Python. The source board is never overwritten.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import pcbnew

from kicad_silk_audit import SILK_TYPES, find_kicad_cli, normalize, run_drc


MM = 1_000_000


def mm(value: float) -> int:
    return int(round(value * MM))


def uuid_of(item) -> str:
    if hasattr(item, "m_Uuid"):
        return item.m_Uuid.AsString()
    return item.GetUuid().AsString()


def rect(box, inflate_mm: float = 0.0) -> tuple[int, int, int, int]:
    grow = mm(inflate_mm)
    return (
        box.GetX() - grow,
        box.GetY() - grow,
        box.GetRight() + grow,
        box.GetBottom() + grow,
    )


def intersects(a, b) -> bool:
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def silk_layer_for(field) -> int:
    return field.GetLayer()


def same_side_pad(pad, silk_layer: int) -> bool:
    layers = pad.GetLayerSet()
    if silk_layer == pcbnew.F_SilkS:
        return layers.Contains(pcbnew.F_Cu) or layers.Contains(pcbnew.F_Mask)
    return layers.Contains(pcbnew.B_Cu) or layers.Contains(pcbnew.B_Mask)


def same_side_footprint(footprint, silk_layer: int) -> bool:
    return (silk_layer == pcbnew.F_SilkS) == (footprint.GetLayer() == pcbnew.F_Cu)


def courtyard_box(footprint, silk_layer: int):
    layer = pcbnew.F_CrtYd if silk_layer == pcbnew.F_SilkS else pcbnew.B_CrtYd
    shape = footprint.GetCourtyard(layer)
    if shape.OutlineCount() > 0:
        return shape.BBox()
    return footprint.GetBoundingBox()


def field_map(board) -> dict[str, tuple[object, object]]:
    mapped = {}
    for footprint in board.GetFootprints():
        reference = footprint.Reference()
        mapped[uuid_of(reference)] = (footprint, reference)
    return mapped


def violating_reference_uuids(audit: dict, mapped: dict) -> set[str]:
    result = set()
    for finding in audit["findings"]:
        for item in finding["items"]:
            item_uuid = item.get("uuid")
            if item_uuid in mapped:
                result.add(item_uuid)
    return result


def obstacle_rects(board, moving_field, silk_layer: int, clearance: float):
    obstacles = []
    moving_uuid = uuid_of(moving_field)

    for footprint in board.GetFootprints():
        if same_side_footprint(footprint, silk_layer):
            obstacles.append(("courtyard", footprint.GetReference(), rect(courtyard_box(footprint, silk_layer), clearance)))
        for pad in footprint.Pads():
            if same_side_pad(pad, silk_layer):
                obstacles.append(("pad", f"{footprint.GetReference()}.{pad.GetNumber()}", rect(pad.GetBoundingBox(), clearance)))

        for field in footprint.GetFields():
            if not field.IsVisible() or field.GetLayer() != silk_layer:
                continue
            if uuid_of(field) == moving_uuid:
                continue
            obstacles.append(("text", field.GetText(), rect(field.GetBoundingBox(), clearance)))

        for graphic in footprint.GraphicalItems():
            if graphic.GetLayer() == silk_layer:
                obstacles.append(("silk", footprint.GetReference(), rect(graphic.GetBoundingBox(), clearance)))

    for drawing in board.GetDrawings():
        if drawing.GetLayer() == silk_layer:
            obstacles.append(("silk", "board", rect(drawing.GetBoundingBox(), clearance)))
    return obstacles


def inside_outline(outline, box) -> bool:
    points = (
        pcbnew.VECTOR2I(box[0], box[1]),
        pcbnew.VECTOR2I(box[2], box[1]),
        pcbnew.VECTOR2I(box[2], box[3]),
        pcbnew.VECTOR2I(box[0], box[3]),
        pcbnew.VECTOR2I((box[0] + box[2]) // 2, (box[1] + box[3]) // 2),
    )
    return all(outline.Contains(point) for point in points)


def perimeter_candidates(box, step_mm: float, max_radius_mm: float):
    left, top, right, bottom = rect(box)
    step = mm(step_mm)
    max_radius = mm(max_radius_mm)
    center_x = (left + right) // 2
    center_y = (top + bottom) // 2

    for distance in range(step, max_radius + step, step):
        x0, x1 = left - distance, right + distance
        y0, y1 = top - distance, bottom + distance
        xs = list(range(x0, x1 + 1, step))
        ys = list(range(y0, y1 + 1, step))
        xs.extend([center_x, left, right])
        ys.extend([center_y, top, bottom])
        seen = set()
        for x in sorted(set(xs)):
            for point in ((x, y0), (x, y1)):
                if point not in seen:
                    seen.add(point)
                    yield point
        for y in sorted(set(ys)):
            for point in ((x0, y), (x1, y)):
                if point not in seen:
                    seen.add(point)
                    yield point


def place_one(board, footprint, field, outline, args) -> dict:
    old_position = field.GetPosition()
    old_angle = field.GetTextAngle().AsDegrees()
    old_size = field.GetTextSize()
    old_thickness = field.GetTextThickness()
    silk_layer = silk_layer_for(field)
    courtyard = courtyard_box(footprint, silk_layer)
    obstacles = obstacle_rects(board, field, silk_layer, args.clearance)
    angles = [old_angle]
    if args.allow_rotate:
        angles.extend([0.0, 90.0])

    size_variants = [(old_size.x, old_size.y, old_thickness, False)]
    if args.allow_shrink and old_size.y > mm(args.min_text_height):
        ratio = old_size.x / old_size.y
        new_y = mm(args.min_text_height)
        size_variants.append(
            (int(round(new_y * ratio)), new_y, min(old_thickness, mm(0.12)), True)
        )

    best = None
    footprint_center = courtyard.Centre()
    for size_x, size_y, thickness, shrunk in size_variants:
        field.SetTextSize(pcbnew.VECTOR2I(size_x, size_y))
        field.SetTextThickness(thickness)
        for x, y in perimeter_candidates(courtyard, args.grid, args.max_radius):
            for angle in dict.fromkeys(round(value % 180.0, 6) for value in angles):
                field.SetPosition(pcbnew.VECTOR2I(x, y))
                field.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
                candidate_box = rect(field.GetBoundingBox(), args.edge_clearance)
                if not inside_outline(outline, candidate_box):
                    continue
                if any(intersects(candidate_box, obstacle[2]) for obstacle in obstacles):
                    continue
                distance = math.hypot(x - footprint_center.x, y - footprint_center.y) / MM
                rotation_penalty = 0.0 if abs(angle - old_angle) < 0.01 else 0.5
                movement = math.hypot(x - old_position.x, y - old_position.y) / MM
                shrink_penalty = 1.0 if shrunk else 0.0
                score = distance + rotation_penalty + movement * 0.05 + shrink_penalty
                if best is None or score < best[0]:
                    best = (score, x, y, angle, size_x, size_y, thickness, shrunk)

    if best is None:
        field.SetPosition(old_position)
        field.SetTextAngle(pcbnew.EDA_ANGLE(old_angle, pcbnew.DEGREES_T))
        field.SetTextSize(old_size)
        field.SetTextThickness(old_thickness)
        return {"reference": footprint.GetReference(), "status": "unresolved"}

    _, x, y, angle, size_x, size_y, thickness, shrunk = best
    field.SetPosition(pcbnew.VECTOR2I(x, y))
    field.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    field.SetTextSize(pcbnew.VECTOR2I(size_x, size_y))
    field.SetTextThickness(thickness)
    return {
        "reference": footprint.GetReference(),
        "status": "moved",
        "from": [old_position.x / MM, old_position.y / MM, old_angle],
        "to": [x / MM, y / MM, angle],
        "text_height_mm": size_y / MM,
        "shrunk": shrunk,
    }


def count_non_silk(raw: dict) -> dict[str, int]:
    counts = {}
    for finding in raw.get("violations", []):
        name = finding.get("type")
        if name in SILK_TYPES:
            continue
        counts[name] = counts.get(name, 0) + 1
    return counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("board", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--kicad-cli")
    parser.add_argument("--clearance", type=float, default=0.10)
    parser.add_argument("--edge-clearance", type=float, default=0.20)
    parser.add_argument("--grid", type=float, default=0.50)
    parser.add_argument("--max-radius", type=float, default=8.0)
    parser.add_argument("--passes", type=int, default=3)
    parser.add_argument("--allow-rotate", action="store_true")
    parser.add_argument("--allow-shrink", action="store_true")
    parser.add_argument("--min-text-height", type=float, default=0.80)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source = args.board.resolve()
    output = args.output.resolve()
    report_path = args.report.resolve()
    if source == output:
        raise ValueError("--output must differ from the source board")

    cli = find_kicad_cli(args.kicad_cli)
    before_drc = output.with_suffix(".before-silk-drc.json")
    after_drc = output.with_suffix(".after-silk-drc.json")
    before_raw = run_drc(source, before_drc, cli)
    before = normalize(before_raw, source)

    board = pcbnew.LoadBoard(str(source))
    outline = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline, True):
        raise RuntimeError("could not build a closed Edge.Cuts outline")
    mapped = field_map(board)
    offenders = violating_reference_uuids(before, mapped)
    ordered = sorted(offenders, key=lambda value: mapped[value][0].GetReference())
    pending = ordered
    move_results = {}
    for _pass in range(max(1, args.passes)):
        next_pending = []
        moved_this_pass = 0
        for item_uuid in pending:
            footprint, field = mapped[item_uuid]
            result = place_one(board, footprint, field, outline, args)
            move_results[item_uuid] = result
            if result["status"] == "moved":
                moved_this_pass += 1
            else:
                next_pending.append(item_uuid)
        pending = next_pending
        if not pending or moved_this_pass == 0:
            break
    moves = [move_results[item_uuid] for item_uuid in ordered]

    output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(output), board)
    source_project = source.with_suffix(".kicad_pro")
    output_project = output.with_suffix(".kicad_pro")
    if not source_project.exists():
        raise FileNotFoundError(
            f"paired KiCad project is required: {source_project}"
        )
    shutil.copy2(source_project, output_project)
    after_raw = run_drc(output, after_drc, cli)
    after = normalize(after_raw, output)
    report = {
        "schema": "silkscreen-relocation-v1",
        "source": str(source),
        "output": str(output),
        "before": before["counts"],
        "after": after["counts"],
        "before_total": before["total"],
        "after_total": after["total"],
        "non_silk_before": count_non_silk(before_raw),
        "non_silk_after": count_non_silk(after_raw),
        "moves": moves,
        "unresolved_findings": after["findings"],
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"before": before["total"], "after": after["total"], "moved": sum(item["status"] == "moved" for item in moves), "unresolved": sum(item["status"] != "moved" for item in moves)}))

    if report["non_silk_before"] != report["non_silk_after"]:
        print("non-silkscreen DRC counts changed; reject candidate", file=sys.stderr)
        return 3
    return 0 if after["total"] < before["total"] else 2


if __name__ == "__main__":
    sys.exit(main())
