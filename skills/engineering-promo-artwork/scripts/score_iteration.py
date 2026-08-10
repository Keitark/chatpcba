"""Record one evidence-bound skill iteration in a project-local ledger."""

import argparse
import datetime
import json
from pathlib import Path


SKILL_NAME = Path(__file__).resolve().parents[1].name
OUTCOMES = ("accepted", "rejected", "no-change", "timeout", "user-review")
CHECKS = ("pass", "fail", "not-applicable")
REVIEWS = ("approved", "rejected", "pending", "not-required")


def default_ledger() -> Path:
    return Path.cwd() / ".pcba-workflow" / "skill-feedback" / SKILL_NAME / "iterations.jsonl"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--method", required=True)
    p.add_argument("--outcome", required=True, choices=OUTCOMES)
    p.add_argument("--improvements", required=True, type=int)
    p.add_argument("--regressions", required=True, type=int)
    p.add_argument("--hard-regressions", required=True, type=int)
    p.add_argument("--machine-check", required=True, choices=CHECKS)
    p.add_argument("--visual-check", required=True, choices=CHECKS)
    p.add_argument("--user-review", required=True, choices=REVIEWS)
    p.add_argument("--evidence", action="append", required=True)
    p.add_argument("--notes", default="")
    p.add_argument("--replayable", action="store_true")
    p.add_argument("--ledger", type=Path, default=default_ledger())
    p.add_argument("--replace", action="store_true")
    a = p.parse_args()

    if min(a.improvements, a.regressions, a.hard_regressions) < 0:
        raise SystemExit("counts must be non-negative")

    raw = a.improvements * 2 - a.regressions * 3
    raw += 2 if a.replayable else 0
    raw += 1 if a.machine_check == "pass" else 0
    raw += 1 if a.visual_check == "pass" else 0
    raw += 1 if a.user_review == "approved" else 0
    if a.machine_check == "fail" or a.visual_check == "fail":
        raw -= 5
    if a.user_review == "rejected":
        raw -= 5
    if a.hard_regressions:
        raw -= 10 * a.hard_regressions

    if a.outcome == "accepted":
        if a.improvements == 0:
            raise SystemExit("accepted requires a measured improvement")
        if a.hard_regressions:
            raise SystemExit("accepted may not contain hard regressions")
        if "fail" in (a.machine_check, a.visual_check):
            raise SystemExit("accepted requires non-failing machine and visual checks")
        if a.user_review in ("pending", "rejected"):
            raise SystemExit("pending or rejected user review is not accepted")
        if raw <= 0:
            raise SystemExit("accepted requires a positive score")
        score = raw
    elif a.outcome == "user-review":
        if a.user_review != "pending":
            raise SystemExit("user-review outcome requires pending user review")
        score = min(raw, 0)
    else:
        caps = {"rejected": -4, "no-change": -1, "timeout": -2}
        score = min(raw, caps[a.outcome])

    if a.hard_regressions:
        score = min(score, -10 * a.hard_regressions)

    entry = {
        "time_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "skill": SKILL_NAME,
        "id": a.id,
        "method": a.method,
        "outcome": a.outcome,
        "score": score,
        "raw_score": raw,
        "improvements": a.improvements,
        "regressions": a.regressions,
        "hard_regressions": a.hard_regressions,
        "checks": {"machine": a.machine_check, "visual": a.visual_check},
        "user_review": a.user_review,
        "evidence": a.evidence,
        "replayable": a.replayable,
        "eligible_for_promotion": a.outcome == "accepted" and a.replayable,
        "notes": a.notes,
    }

    a.ledger.parent.mkdir(parents=True, exist_ok=True)
    prior = []
    if a.ledger.exists():
        prior = [json.loads(line) for line in a.ledger.read_text(encoding="utf-8").splitlines() if line.strip()]
    exists = any(old.get("id") == a.id for old in prior)
    if exists and not a.replace:
        raise SystemExit(f"iteration id already exists: {a.id}")
    prior = [old for old in prior if old.get("id") != a.id]
    prior.append(entry)
    a.ledger.write_text(
        "".join(json.dumps(old, ensure_ascii=False) + "\n" for old in prior),
        encoding="utf-8",
    )
    entry["ledger"] = str(a.ledger)
    entry["replaced"] = exists
    print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
