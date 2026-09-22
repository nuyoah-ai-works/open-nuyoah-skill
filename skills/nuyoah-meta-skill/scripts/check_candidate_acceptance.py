#!/usr/bin/env python3
"""Apply the deterministic part of the candidate acceptance contract."""

import argparse
import json
import re
import sys
from pathlib import Path


LEVELS = {
    "L0_structure",
    "L1_routing",
    "L2_behavior",
    "L3_environment",
    "L4_regression",
}
PASS_STATUSES = {"PASS", "PASS_SCOPED"}
PENDING_STATUSES = {"PARTIAL", "UNVERIFIED"}
EVIDENCE_ORDER = {
    "DESIGN_ONLY": 0,
    "STRUCTURE_VERIFIED": 1,
    "ROUTING_VERIFIED": 2,
    "BEHAVIOR_VERIFIED": 3,
    "REAL_WORLD_VERIFIED": 4,
}
RISK_POLICY = {
    "LOW": {
        "required_levels": {"L0_structure", "L1_routing", "L2_behavior"},
        "minimum_evidence_state": "BEHAVIOR_VERIFIED",
        "requires_baseline": False,
        "requires_stop_and_rollback": False,
    },
    "MEDIUM": {
        "required_levels": {"L0_structure", "L1_routing", "L2_behavior", "L4_regression"},
        "minimum_evidence_state": "BEHAVIOR_VERIFIED",
        "requires_baseline": True,
        "requires_stop_and_rollback": False,
    },
    "HIGH": {
        "required_levels": LEVELS,
        "minimum_evidence_state": "REAL_WORLD_VERIFIED",
        "requires_baseline": True,
        "requires_stop_and_rollback": True,
    },
}


def nonempty_list(value):
    return isinstance(value, list) and bool(value) and all(str(item).strip() for item in value)


def missing_evidence_paths(value, report_dir):
    missing = []
    if not nonempty_list(value):
        return ["<missing>"]
    for item in value:
        if not isinstance(item, str):
            missing.append("<non-string>")
            continue
        path = Path(item).expanduser()
        if not path.is_absolute():
            path = report_dir / path
        if not path.is_file():
            missing.append(item)
    return missing


def load_report(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("report_unreadable_or_invalid_json: {}".format(exc))
    if not isinstance(data, dict):
        raise ValueError("report_root_must_be_object")
    return data


def frontmatter_name(skill_path):
    try:
        content = skill_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError("skill_unreadable: {}".format(exc))
    match = re.match(r"^---\n(.*?)\n---", content, flags=re.DOTALL)
    if not match:
        raise ValueError("skill_frontmatter_missing")
    name_match = re.search(r"^name:\s*([^\n]+)$", match.group(1), flags=re.MULTILINE)
    if not name_match:
        raise ValueError("skill_frontmatter_name_missing")
    return name_match.group(1).strip().strip('"\'')


def evaluate(candidate_dir, report, report_dir):
    blocking = []
    pending = []
    passed = []

    if not candidate_dir.is_dir():
        blocking.append("candidate_path_not_directory")
        return blocking, pending, passed, None

    skill_path = candidate_dir / "SKILL.md"
    if not skill_path.is_file():
        blocking.append("candidate_skill_missing")
        return blocking, pending, passed, None

    try:
        actual_name = frontmatter_name(skill_path)
    except ValueError as exc:
        blocking.append(str(exc))
        return blocking, pending, passed, None

    report_name = str(report.get("candidate_name", "")).strip()
    if report_name != actual_name:
        blocking.append("candidate_name_mismatch")
    elif candidate_dir.name != actual_name:
        blocking.append("candidate_directory_name_mismatch")
    else:
        passed.append("candidate_identity")

    if report.get("schema_version") != 1:
        blocking.append("unsupported_schema_version")

    risk = str(report.get("risk_level", "")).upper()
    policy = RISK_POLICY.get(risk)
    if not policy:
        blocking.append("invalid_risk_level")
        return blocking, pending, passed, actual_name
    passed.append("risk_policy:{}".format(risk))

    levels = report.get("validation_levels")
    if not isinstance(levels, dict):
        blocking.append("validation_levels_missing")
        levels = {}

    for level_name, record in levels.items():
        if level_name in LEVELS and isinstance(record, dict):
            if str(record.get("status", "")).upper() == "FAIL":
                reason = "{}:FAIL".format(level_name)
                if reason not in blocking:
                    blocking.append(reason)

    for level in sorted(policy["required_levels"]):
        record = levels.get(level)
        if not isinstance(record, dict):
            pending.append("{}:missing".format(level))
            continue
        status = str(record.get("status", "")).upper()
        evidence = record.get("evidence")
        if status == "FAIL":
            reason = "{}:FAIL".format(level)
            if reason not in blocking:
                blocking.append(reason)
        elif status in PENDING_STATUSES or not status:
            pending.append("{}:{}".format(level, status or "missing_status"))
        elif status not in PASS_STATUSES:
            blocking.append("{}:invalid_status".format(level))
        elif not nonempty_list(evidence):
            pending.append("{}:missing_evidence".format(level))
        elif missing_evidence_paths(evidence, report_dir):
            pending.append("{}:unreadable_evidence_path".format(level))
        elif status == "PASS_SCOPED" and not str(record.get("scope", "")).strip():
            pending.append("{}:missing_scope".format(level))
        else:
            passed.append(level)

    evidence_state = str(report.get("evidence_state", "")).upper()
    minimum_state = policy["minimum_evidence_state"]
    if evidence_state not in EVIDENCE_ORDER:
        blocking.append("invalid_evidence_state")
    elif EVIDENCE_ORDER[evidence_state] < EVIDENCE_ORDER[minimum_state]:
        pending.append("evidence_state_below_{}".format(minimum_state))
    else:
        passed.append("evidence_state:{}".format(evidence_state))

    observed_case_evidence = report.get("observed_case_evidence")
    if not nonempty_list(observed_case_evidence):
        pending.append("observed_case_evidence_missing")
    elif missing_evidence_paths(observed_case_evidence, report_dir):
        pending.append("observed_case_evidence_unreadable")
    else:
        passed.append("observed_case_evidence")

    if policy["requires_baseline"]:
        baseline = report.get("baseline")
        if not isinstance(baseline, dict):
            pending.append("baseline_missing")
        elif str(baseline.get("status", "")).upper() not in {"OBSERVED", "PROVIDED"}:
            pending.append("baseline_not_observed_or_provided")
        elif not nonempty_list(baseline.get("evidence")):
            pending.append("baseline_evidence_missing")
        elif missing_evidence_paths(baseline.get("evidence"), report_dir):
            pending.append("baseline_evidence_unreadable")
        else:
            passed.append("baseline")

    if policy["requires_stop_and_rollback"]:
        if not nonempty_list(report.get("stop_conditions")):
            pending.append("stop_conditions_missing")
        else:
            passed.append("stop_conditions")
        if not nonempty_list(report.get("rollback_conditions")):
            pending.append("rollback_conditions_missing")
        else:
            passed.append("rollback_conditions")

    if not nonempty_list(report.get("external_actions_not_taken")):
        pending.append("external_actions_not_taken_missing")
    else:
        passed.append("external_actions_not_taken")

    requested = str(report.get("requested_enablement", "")).upper()
    if requested != "ACCEPTED":
        pending.append("requested_enablement_is_not_ACCEPTED")

    return blocking, pending, passed, actual_name


def main():
    parser = argparse.ArgumentParser(
        description="Check whether a Skill candidate has the mechanical evidence required for acceptance."
    )
    parser.add_argument("candidate_dir", type=Path)
    parser.add_argument("--report", required=True, type=Path, help="Acceptance evidence JSON file.")
    args = parser.parse_args()

    try:
        report = load_report(args.report)
        blocking, pending, passed, actual_name = evaluate(
            args.candidate_dir.resolve(), report, args.report.resolve().parent
        )
    except ValueError as exc:
        blocking, pending, passed, actual_name = [str(exc)], [], [], None

    if blocking:
        decision = "BLOCK"
        exit_code = 2
    elif pending:
        decision = "KEEP_PROVISIONAL"
        exit_code = 1
    else:
        decision = "PROMOTE"
        exit_code = 0

    result = {
        "decision": decision,
        "candidate_name": actual_name,
        "blocking_reasons": blocking,
        "pending_reasons": pending,
        "passed_checks": passed,
        "note": "This gate verifies declared mechanical evidence, not the truth or quality of behavioral and real-world claims.",
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.write(rendered)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
