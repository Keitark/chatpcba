#!/usr/bin/env python3
"""Report locally available PCBA simulation and EDA backends."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess


TOOLS = {
    "ngspice": ["ngspice"],
    "xyce": ["Xyce", "xyce"],
    "qucs-s": ["qucs-s"],
    "kicad-cli": ["kicad-cli"],
}

WINDOWS_CANDIDATES = {
    "kicad-cli": [r"%ProgramFiles%\KiCad\10.0\bin\kicad-cli.exe"],
    "kicad-embedded-ngspice": [r"%ProgramFiles%\KiCad\10.0\bin\ngspice.dll"],
    "easyeda": [
        r"%ProgramFiles%\EasyEDA\EasyEDA.exe",
        r"%ProgramFiles%\EasyEDA Pro\EasyEDA.exe",
    ],
}


def first_existing(paths: list[str]) -> str | None:
    for value in paths:
        path = Path(os.path.expandvars(value))
        if path.exists():
            return str(path.resolve())
    return None


def command_path(names: list[str]) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return str(Path(found).resolve())
    return None


def version(path: str | None) -> str | None:
    if not path or Path(path).suffix.lower() == ".dll":
        return None
    for flag in ("--version", "-v"):
        try:
            result = subprocess.run(
                [path, flag],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            text = (result.stdout or result.stderr).strip().splitlines()
            if text:
                return text[0][:240]
        except (OSError, subprocess.TimeoutExpired):
            continue
    return None


def detect() -> dict[str, object]:
    backends: dict[str, dict[str, object]] = {}
    for name, commands in TOOLS.items():
        path = command_path(commands)
        if not path and name in WINDOWS_CANDIDATES:
            path = first_existing(WINDOWS_CANDIDATES[name])
        backends[name] = {
            "available": bool(path),
            "path": path,
            "version": version(path),
            "role": "batch" if name in {"ngspice", "xyce"} else "adapter-or-gui",
        }
    for name in ("kicad-embedded-ngspice", "easyeda"):
        path = first_existing(WINDOWS_CANDIDATES[name])
        backends[name] = {
            "available": bool(path),
            "path": path,
            "version": None,
            "role": "embedded-or-adapter",
        }
    return {
        "schema": "pcba-simulation-backends-v1",
        "preferredBatchBackend": "ngspice",
        "backends": backends,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()
    print(json.dumps(detect(), indent=2 if args.pretty else None, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
