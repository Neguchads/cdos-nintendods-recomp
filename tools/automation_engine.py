"""CDOS v1.2 deterministic planning and policy helpers; never write GitHub."""
import argparse
import copy
import json
import re
from pathlib import Path

from automation_state import MODULES, REPO, require, utc, validate, validate_reservation

REQUIRED_CHECKS = frozenset({
    "Python & Manifest (ubuntu-latest)", "Python & Manifest (windows-latest)",
    "Clean-Room Guard, Shell & Patch Lint", "Native source unit tests (ROM-free)",
    "Analyze (python)", "Analyze (c-cpp)", "Audit workflow security",
    "dashboard", "quality / python-quality",
})
ACTIVE = {"reserved", "running", "verifying"}
TERMINAL = {"done", "blocked", "failed", "dead_letter"}
KINDS = {"reconcile", "merge", "audit", "report", "state_sync", "qa"}
RISKS = {"docs_test", "runtime", "security", "distribution"}
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def link(value):
    return isinstance(value, str) and value.startswith("https://github.com/" + REPO + "/")


def initialize(state):
    """Keep the v1.1 wire protocol; add v1.2 data without erasing history."""
    validate(state)
    result = copy.deepcopy(state)
    result.setdefault("engine", {"version": "1.2", "queue": {}, "evidence": {},
                                 "dead_letter": {}, "last_observation": None})
    validate_engine(result)
    return result


def validate_engine(state):
    validate(state)
    eng = state.get("engine")
    require(isinstance(eng, dict) and eng.get("version") == "1.2", "engine unavailable")
    for key in ("queue", "evidence", "dead_letter"):
        require(isinstance(eng.get(key), dict), "invalid " + key)
    active = []
    for key, item in eng["queue"].items():
        require(isinstance(key, str) and isinstance(item, dict)
                and item.get("status") in ACTIVE | TERMINAL, "invalid queue entry")
        if item["status"] in ACTIVE:
            active.append(key)
    require(len(active) <= 1, "overlapping tasks")
    if active:
        require(state["run"] and state["run"]["in_flight"]
                and state["run"]["in_flight"]["key"] == active[0], "in-flight mismatch")
    for key in eng["dead_letter"]:
        require(eng["queue"].get(key, {}).get("status") == "dead_letter", "invalid dead letter")
    require("last_observation" in eng, "missing observation")


def observation(value):
    require(isinstance(value, dict) and sha(value.get("development")) and sha(value.get("main")),
            "invalid observed refs")
    require(isinstance(value.get("release"), str) and re.fullmatch(r"v\d+\.\d+\.\d+", value["release"]),
            "invalid stable release")
    utc(value["observed_at"])
    assets = value.get("release_assets")
    require(isinstance(assets, list), "missing release assets")
    names = set()
    for asset in assets:
        require(isinstance(asset, dict) and isinstance(asset.get("name"), str)
                and asset["name"] not in names and isinstance(asset.get("digest"), str)
                and DIGEST.fullmatch(asset["digest"]) and type(asset.get("size")) is int
                and asset["size"] >= 0, "invalid asset metadata")
        names.add(asset["name"])
    return value


def drift(state, observed):
    validate_engine(state)
    obs = observation(observed)
    previous = state["baseline"]
    changed = [key for key in ("development", "main", "release") if previous.get(key) != obs[key]]
    order = lambda items: sorted(items, key=lambda item: item["name"])
    if order(previous.get("release_assets", [])) != order(obs["release_assets"]):
        changed.append("release_assets")
    return {"changed": changed, "release_audit_due": bool({"release", "release_assets"} & set(changed)),
            "main_read_only": True, "evidence": "github_asset_metadata_only"}


def health(state, now):
    validate_engine(state)
    current = utc(now)
    lease, run = state["lease"], state["run"]
    reasons = []
    if state["circuit"]["status"] != "closed":
        reasons.append("circuit_open")
    if lease and utc(lease["expires_at"]) <= current:
        reasons.append("expired_lease_requires_human_recovery")
    if run and run["in_flight"]:
        reasons.append("in_flight")
    if state["engine"]["dead_letter"]:
        reasons.append("dead_letter_review")
    if any(stamp is not None and utc(stamp) > current for stamp in state["modules"].values()):
        reasons.append("future_module_timestamp")
    return {"status": "attention" if reasons else ("busy" if lease else "idle"),
            "reasons": reasons, "remaining": 3 - run["used"] if run else 3,
            "uninitialized_modules": sorted(k for k, v in state["modules"].items() if v is None)}


def task_shape(task):
    require(isinstance(task, dict) and isinstance(task.get("key"), str) and task["key"],
            "invalid task key")
    require(task.get("repository") == REPO and task.get("module") in MODULES
            and task.get("kind") in KINDS and task.get("risk") in RISKS, "scope or task class")
    require(type(task.get("priority")) is int and 0 <= task["priority"] <= 3, "priority")
    require(isinstance(task.get("dependencies"), list)
            and all(isinstance(k, str) and k for k in task["dependencies"])
            and len(set(task["dependencies"])) == len(task["dependencies"]), "dependencies")
    require(task["key"] not in task["dependencies"], "self dependency")
    require(isinstance(task.get("target"), str) and task["target"], "target")
    require(task.get("branch") == ("development" if task["kind"] in {"merge", "reconcile"}
                                  else "automation/cdos-state" if task["kind"] == "state_sync"
                                  else "read_only"), "forbidden target branch")
    require(sha(task.get("head")) and sha(task.get("base")), "exact SHA required")
    utc(task["due_at"])
    return task


def completed(state, key):
    return state["tasks"].get(key, {}).get("outcome") == "done"


def plan(state, candidates, now):
    validate_engine(state)
    current = utc(now)
    by_key = {}
    for candidate in candidates:
        task = task_shape(candidate)
        require(task["key"] not in by_key, "duplicate candidate")
        by_key[task["key"]] = task

    def visit(key, trail, seen):
        require(key not in trail, "dependency cycle")
        if key in seen or completed(state, key):
            return
        require(key in by_key, "unknown dependency: " + key)
        for dep in by_key[key]["dependencies"]:
            visit(dep, trail | {key}, seen)
        seen.add(key)

    seen = set()
    for key in by_key:
        visit(key, set(), seen)
    report = health(state, now)
    eligible, blocked = [], {}
    for key, task in by_key.items():
        if key in state["tasks"] or key in state["engine"]["dead_letter"]:
            blocked[key] = "already recorded; new evidence key required"
        elif utc(task["due_at"]) > current:
            blocked[key] = "not due"
        elif any(not completed(state, dep) for dep in task["dependencies"]):
            blocked[key] = "dependency pending"
        elif task.get("human_blocked") is True:
            blocked[key] = "human QA pending"
        else:
            eligible.append(task)
    eligible.sort(key=lambda task: (task["priority"], utc(task["due_at"]), task["key"]))
    if report["reasons"]:
        return {"selected": [], "blocked": blocked, "health": report}
    return {"selected": [t["key"] for t in eligible[:report["remaining"]]],
            "blocked": blocked, "health": report}


def human_evidence(value, task):
    return (isinstance(value, dict) and value.get("human") is True
            and value.get("head") == task["head"] and value.get("result") == "pass"
            and all(isinstance(value.get(k), str) and value[k].strip()
                    for k in ("reviewer", "environment", "procedure", "date"))
            and link(value.get("url")))


def gate(task, observed, evidence):
    """A pure fail-closed gate over live evidence supplied by the caller."""
    task_shape(task)
    obs = observation(observed)
    require(isinstance(evidence, dict), "missing evidence")
    errors = []
    if evidence.get("head") != task["head"] or evidence.get("base") != task["base"]:
        errors.append("stale evidence")
    if task["kind"] in {"merge", "reconcile"} and task["base"] != obs["development"]:
        errors.append("development moved")
    if task.get("human_blocked") is True:
        errors.append("human QA pending")
    if task["kind"] == "merge":
        for name in ("scope_reviewed", "license_reviewed", "security_reviewed",
                     "merge_candidate_verified", "rules_satisfied", "no_blocking_reviews"):
            if evidence.get(name) is not True:
                errors.append(name)
        if evidence.get("rollback") != task["base"]:
            errors.append("rollback reference")
        review = evidence.get("review")
        if review != "independent" and not (task["risk"] == "docs_test" and review == "maintainer_assisted"):
            errors.append("review mode")
        checks = evidence.get("checks", {})
        additional = evidence.get("additional_required_checks", [])
        require(isinstance(checks, dict) and isinstance(additional, list)
                and all(isinstance(k, str) for k in additional), "invalid check set")
        for name in sorted(REQUIRED_CHECKS | set(additional)):
            check = checks.get(name, {})
            if not isinstance(check, dict) or check.get("head") != task["head"] or check.get("status") != "completed" or check.get("conclusion") != "success":
                errors.append("check: " + name)
        if task["risk"] in {"runtime", "distribution"}:
            build = evidence.get("windows_build", {})
            if not isinstance(build, dict) or build.get("head") != task["head"] or build.get("result") != "pass" or not link(build.get("url")):
                errors.append("full Windows build")
            if not human_evidence(evidence.get("human_qa"), task):
                errors.append("human QA evidence")
    if task["kind"] == "qa" and not human_evidence(evidence.get("human_qa"), task):
        errors.append("human QA evidence")
    return {"allowed": not errors, "errors": errors}


def owned(state, owner, now):
    validate_engine(state)
    require(state["lease"] and state["lease"]["owner"] == owner, "lease owner mismatch")
    require((utc(state["lease"]["expires_at"]) - utc(now)).total_seconds() >= 300,
            "lease expired or insufficient time")
    require(state["circuit"]["status"] == "closed", "open circuit")


def reserve(state, task, observed, evidence, owner, now):
    owned(state, owner, now)
    require(task["key"] in plan(state, [task], now)["selected"], "task ineligible")
    require(gate(task, observed, evidence)["allowed"], "policy gate rejected")
    result = copy.deepcopy(state)
    result["run"]["used"] += 1
    result["run"]["in_flight"] = {**task, "started_at": now, "expected_outcome": task["kind"],
                                   "rollback": task["base"]}
    validate_reservation(state, result, now)
    result["engine"]["queue"][task["key"]] = {"status": "reserved", "attempts": 1}
    validate_engine(result)
    return result


def transition(state, owner, now, target):
    owned(state, owner, now)
    result = copy.deepcopy(state)
    key = result["run"]["in_flight"]["key"]
    item = result["engine"]["queue"][key]
    require((item["status"], target) in {("reserved", "running"), ("running", "verifying")},
            "invalid transition")
    item["status"] = target
    validate_engine(result)
    return result


def retry(state, owner, now, receipt):
    owned(state, owner, now)
    result = copy.deepcopy(state)
    key = result["run"]["in_flight"]["key"]
    item = result["engine"]["queue"][key]
    require(item["status"] in {"running", "verifying"} and item["attempts"] == 1
            and receipt.get("transient") is True and receipt.get("mutation_absent") is True
            and receipt.get("corrected_evidence_verified") is True and link(receipt.get("url")),
            "retry not safe")
    item["attempts"] = 2
    item["status"] = "reserved"
    item["retry_evidence"] = copy.deepcopy(receipt)
    validate_engine(result)
    return result


def finish(state, owner, now, outcome, receipt):
    owned(state, owner, now)
    require(outcome in {"done", "blocked", "failed"}, "invalid outcome")
    result = copy.deepcopy(state)
    task = result["run"]["in_flight"]
    key = task["key"]
    item = result["engine"]["queue"][key]
    require(item["status"] in ACTIVE and key not in result["tasks"], "already completed")
    require(isinstance(receipt, dict) and receipt.get("verified") is True
            and sha(receipt.get("sha")) and link(receipt.get("url"))
            and isinstance(receipt.get("reason"), str) and receipt["reason"], "unverified receipt")
    require(outcome != "done" or item["status"] == "verifying", "verification required")
    critical = receipt.get("critical") is True
    require(not critical or outcome == "failed", "critical outcome must fail")
    if outcome == "failed" and (critical or item["attempts"] >= 2):
        outcome = "dead_letter"
        result["circuit"] = {"status": "open", "failures": item["attempts"], "reason": receipt["reason"]}
        result["engine"]["dead_letter"][key] = copy.deepcopy(receipt)
    item["status"] = outcome
    result["engine"]["evidence"][key] = {**copy.deepcopy(receipt), "recorded_at": now,
                                         "head": task["head"], "base": task["base"]}
    result["tasks"][key] = {"module": task["module"], "target": task["target"], "outcome": outcome,
                            "sha": receipt["sha"], "url": receipt["url"], "retries": item["attempts"] - 1,
                            "reason": receipt["reason"]}
    if outcome == "done":
        result["modules"][task["module"]] = now
    result["run"]["in_flight"] = None
    validate_engine(result)
    return result


def synchronize(state, observed, owner, now):
    """Refresh observed metadata only under a reserved state-sync task."""
    owned(state, owner, now)
    task = state["run"]["in_flight"]
    require(task and task["kind"] == "state_sync", "state sync not reserved")
    obs = observation(observed)
    require(task["head"] == obs["development"] and task["base"] == obs["main"], "stale observation")
    result = copy.deepcopy(state)
    report = drift(state, obs)
    result["baseline"] = {**copy.deepcopy(obs), "release_evidence":
                          "github_asset_metadata_only" if report["release_audit_due"]
                          else state["baseline"].get("release_evidence", "github_asset_metadata_only")}
    result["engine"]["last_observation"] = copy.deepcopy(obs)
    validate_engine(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("initialize", "plan", "gate", "health", "drift",
                                               "reserve", "transition", "retry", "finish", "synchronize"))
    parser.add_argument("input", type=Path, help="JSON object of keyword arguments")
    args = parser.parse_args()
    kwargs = json.loads(args.input.read_text(encoding="utf-8"))
    operations = {name: globals()[name] for name in
                  ("initialize", "plan", "gate", "health", "drift", "reserve", "transition", "retry", "finish", "synchronize")}
    print(json.dumps(operations[args.operation](**kwargs), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
