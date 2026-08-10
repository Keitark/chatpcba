#!/usr/bin/env python3
"""Run KiCad DRC and emit a normalized silkscreen-collision report."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path


SILK_TYPES = {
    "silk_overlap",
    "silk_over_copper",
    "silk_edge_clearance",
}


def find_kicad_cli(explicit: str | None) -> str:
    if explicit:
        return explicit
    found = shutil.which("kicad-cli")
    if found:
        return found
    windows = Path(os.path.expandvars(r"%ProgramFiles%\KiCad\10.0\bin\kicad-cli.exe"))
    if windows.exists():
        return str(windows)
    raise FileNotFoundError("kicad-cli was not found; pass --kicad-cli")


def run_drc(board: Path, output: Path, kicad_cli: str) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        kicad_cli,
        "pcb",
        "drc",
        "--format",
        "json",
        "--units",
        "mm",
        "--severity-all",
        "--output",
        str(output),
        str(board),
    ]
    completed = subprocess.run(
        command,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"kicad-cli DRC failed ({completed.returncode})\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
        )
    return json.loads(output.read_text(encoding="utf-8"))


def normalize(report: dict, board: Path) -> dict:
    violations = report.get("violations", [])
    findings = []
    for violation in violations:
        if violation.get("type") not in SILK_TYPES:
            continue
        findings.append(
            {
                "type": violation.get("type"),
                "severity": violation.get("severity"),
                "description": violation.get("description"),
                "items": [
                    {
                        "uuid": item.get("uuid"),
                        "description": item.get("description"),
                        "x_mm": (item.get("pos") or {}).get("x"),
                        "y_mm": (item.get("pos") or {}).get("y"),
                    }
                    for item in violation.get("items", [])
                ],
            }
        )
    counts = Counter(item["type"] for item in findings)
    return {
        "schema": "silkscreen-audit-v1",
        "board": str(board.resolve()),
        "counts": {name: counts.get(name, 0) for name in sorted(SILK_TYPES)},
        "total": len(findings),
        "findings": findings,
    }


def markdown(audit: dict) -> str:
    lines = [
        "# Silkscreen audit",
        "",
        f"Board: `{audit['board']}`",
        "",
        "| Finding | Count |",
        "|---|---:|",
    ]
    for name, count in audit["counts"].items():
        lines.append(f"| `{name}` | {count} |")
    lines.extend(["", f"Total: **{audit['total']}**", "", "## Items", ""])
    for index, finding in enumerate(audit["findings"], 1):
        items = "; ".join(
            f"{item['description']} [{item['uuid']}]"
            for item in finding["items"]
        )
        lines.append(f"{index}. `{finding['type']}` — {items}")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("board", type=Path)
    parser.add_argument("--drc-json", type=Path)
    parser.add_argument("--report-json", type=Path)
    parser.add_argument("--report-md", type=Path)
    parser.add_argument("--kicad-cli")
    parser.add_argument("--fail-on-findings", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    board = args.board.resolve()
    if not board.exists():
        raise FileNotFoundError(board)
    drc_json = args.drc_json or board.with_suffix(".silk-drc.json")
    report = run_drc(board, drc_json, find_kicad_cli(args.kicad_cli))
    audit = normalize(report, board)

    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(
            json.dumps(audit, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    if args.report_md:
        args.report_md.parent.mkdir(parents=True, exist_ok=True)
        args.report_md.write_text(markdown(audit), encoding="utf-8")

    print(json.dumps({"counts": audit["counts"], "total": audit["total"]}))
    if args.fail_on_findings and audit["total"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
