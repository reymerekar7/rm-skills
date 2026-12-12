#!/usr/bin/env python3
"""Fill the interactive scorecard template with interview answers.

Usage:
    python3 build_scorecard.py <answers.json> <output.html>

The JSON follows the schema in SKILL.md. The template lives at
../assets/scorecard-template.html relative to this script. Standard library only.
"""
import json
import sys
from pathlib import Path

PLACEHOLDER = "/*__SCORECARD_DATA__*/null"
WHO = {"sw", "ai", "person", "unk"}
PER = {"week", "month", "quarter", "year"}


def check(data):
    problems = []
    wfs = data.get("workflows")
    if not isinstance(wfs, list) or not wfs:
        problems.append("`workflows` must be a non-empty list")
        return problems
    for i, w in enumerate(wfs):
        tag = f"workflows[{i}] ({w.get('name') or 'unnamed'})"
        if not w.get("name"):
            problems.append(f"{tag}: missing `name`")
        for k in ("runs", "min", "build", "runCost", "weeks"):
            v = w.get(k)
            if v is not None and not isinstance(v, (int, float)):
                problems.append(f"{tag}: `{k}` must be a number or null, got {v!r}")
        for k, v in (w.get("hours") or {}).items():
            if v is not None and not isinstance(v, (int, float)):
                problems.append(f"{tag}: hours.{k} must be a number or null, got {v!r}")
        if w.get("per", "week") not in PER:
            problems.append(f"{tag}: `per` must be one of {sorted(PER)}, got {w.get('per')!r}")
        for k in ("vary", "data", "rev", "ask"):
            v = w.get(k, 0)
            if v not in (0, 1, 2, 3):
                problems.append(f"{tag}: `{k}` must be 0 (unknown) or 1-3, got {v!r}")
        for j, s in enumerate(w.get("steps", [])):
            if s.get("who", "unk") not in WHO:
                problems.append(f"{tag}: steps[{j}].who must be one of {sorted(WHO)}")
        for k, lever in (w.get("levers") or {}).items():
            amt = lever.get("amount", 0) if isinstance(lever, dict) else 0
            if amt is not None and not isinstance(amt, (int, float)):
                problems.append(f"{tag}: levers.{k}.amount must be a number")
    focus = data.get("focus", 0)
    if not isinstance(focus, int) or not 0 <= focus < len(wfs):
        problems.append(f"`focus` must be an index into workflows (0-{len(wfs) - 1}), got {focus!r}")
    return problems


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = json.loads(src.read_text())
    problems = check(data)
    if problems:
        sys.exit("Fix these before building:\n- " + "\n- ".join(problems))
    template = (Path(__file__).resolve().parent.parent / "assets" / "scorecard-template.html").read_text()
    if PLACEHOLDER not in template:
        sys.exit("Template placeholder not found; is assets/scorecard-template.html intact?")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(template.replace(PLACEHOLDER, blob, 1))
    print(f"Wrote {out} ({len(data['workflows'])} workflow(s))")


if __name__ == "__main__":
    main()
