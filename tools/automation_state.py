"""Validate CDOS operational state and reservation transitions; no network writes."""
import argparse
import json
from datetime import datetime
from pathlib import Path

REPO = "Neguchads/cdos-nintendods-recomp"
MODULES = {"pr_consolidation", "issue_intelligence", "security_license",
           "native_regression", "release_assurance", "branch_governance",
           "documentation_sync", "community_report"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def utc(value):
    require(isinstance(value, str) and value.endswith("Z"), "UTC required")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate(state):
    require(isinstance(state, dict), "state object required")
    require(state.get("version") == 1 and state.get("policy") == "1.1", "unsupported version")
    require(state.get("repository") == REPO and state.get("mode") == "adaptive", "scope")
    require(type(state.get("max_tasks")) is int and state["max_tasks"] == 3, "task limit")
    keys = {"lease", "run", "modules", "weekly_report", "tasks", "circuit", "baseline", "last_completed_run"}
    require(keys <= state.keys(), "missing fields")
    require(isinstance(state["modules"], dict) and set(state["modules"]) == MODULES, "modules")
    for stamp in state["modules"].values():
        if stamp is not None:
            utc(stamp)
    require(isinstance(state["tasks"], dict), "journal")
    circuit = state["circuit"]
    require(isinstance(circuit, dict) and circuit.get("status") in {"closed", "open"}, "circuit")
    require(type(circuit.get("failures")) is int and circuit["failures"] >= 0, "failures")
    require(circuit["status"] != "open" or bool(circuit.get("reason")), "open reason")
    lease, run = state["lease"], state["run"]
    require((lease is None) == (run is None), "lease/run mismatch")
    if lease is None:
        return
    require(isinstance(lease, dict) and isinstance(run, dict), "lease/run")
    require(bool(lease.get("owner")) and lease["owner"] == run.get("id"), "owner")
    require(0 < (utc(lease["expires_at"]) - utc(lease["acquired_at"])).total_seconds() <= 3600, "duration")
    require(type(run.get("used")) is int and 0 <= run["used"] <= 3 and run.get("limit") == 3, "budget")
    require("in_flight" in run, "missing in-flight marker")
    if run["in_flight"] is not None:
        task = run["in_flight"]
        require(isinstance(task, dict) and bool(task.get("key")) and task.get("module") in MODULES, "task")
        require(run["used"] >= 1 and task["key"] not in state["tasks"], "duplicate or unreserved task")


def validate_reservation(before, after, now):
    validate(before)
    validate(after)
    require(before["lease"] is not None and before["lease"] == after["lease"], "lease changed")
    require(before["circuit"]["status"] == after["circuit"]["status"] == "closed", "circuit open")
    require((utc(before["lease"]["expires_at"]) - utc(now)).total_seconds() >= 300, "lease expired/short")
    old, new = before["run"], after["run"]
    require(old["in_flight"] is None and new["in_flight"] is not None, "overlap")
    require(new["used"] == old["used"] + 1, "reservation must consume one slot")
    require(before.keys() == after.keys(), "state fields changed")
    for key in before:
        if key != "run":
            require(before[key] == after[key], "unrelated state changed")
    require(old.keys() == new.keys(), "run fields changed")
    for key in old:
        if key not in {"used", "in_flight"}:
            require(old[key] == new[key], "run identity changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path)
    args = parser.parse_args()
    validate(json.loads(args.state.read_text(encoding="utf-8")))
    print("CDOS automation state valid")
