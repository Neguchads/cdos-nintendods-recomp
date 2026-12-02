"""Test source-only state and reservation guardrails."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from automation_state import MODULES, REPO, validate, validate_reservation


def state(used=0):
    return {"version": 1, "policy": "1.1", "repository": REPO, "mode": "adaptive",
            "max_tasks": 3, "lease": {"owner": "run-1", "acquired_at": "2026-12-02T22:00:00Z",
            "expires_at": "2026-12-02T23:00:00Z"},
            "run": {"id": "run-1", "kind": "scheduled", "used": used, "limit": 3,
                    "started_at": "2026-12-02T22:00:00Z", "in_flight": None},
            "modules": dict.fromkeys(MODULES), "weekly_report": None, "tasks": {},
            "circuit": {"status": "closed", "failures": 0, "reason": None},
            "baseline": {}, "last_completed_run": None}


def reserve(old):
    new = copy.deepcopy(old)
    new["run"]["used"] += 1
    new["run"]["in_flight"] = {"key": "pr:90:merge:head:base", "module": "pr_consolidation"}
    return new


class StateTests(unittest.TestCase):
    def test_idle_and_reservation(self):
        old = state()
        validate(old)
        validate_reservation(old, reserve(old), "2026-12-02T22:10:00Z")
        old["lease"] = old["run"] = None
        validate(old)

    def test_budget(self):
        old = state(3)
        with self.assertRaises(ValueError):
            validate_reservation(old, reserve(old), "2026-12-02T22:10:00Z")

    def test_expiry(self):
        old = state()
        with self.assertRaises(ValueError):
            validate_reservation(old, reserve(old), "2026-12-02T22:56:00Z")

    def test_open_circuit(self):
        old = state()
        old["circuit"] = {"status": "open", "failures": 2, "reason": "blocked"}
        with self.assertRaises(ValueError):
            validate_reservation(old, reserve(old), "2026-12-02T22:10:00Z")

    def test_idempotency(self):
        old = state()
        old["tasks"]["pr:90:merge:head:base"] = {"outcome": "done"}
        with self.assertRaises(ValueError):
            validate_reservation(old, reserve(old), "2026-12-02T22:10:00Z")

    def test_overlap_and_owner(self):
        old = reserve(state())
        with self.assertRaises(ValueError):
            validate_reservation(old, reserve(old), "2026-12-02T22:10:00Z")
        old = state()
        new = reserve(old)
        new["lease"]["owner"] = "other"
        with self.assertRaises(ValueError):
            validate_reservation(old, new, "2026-12-02T22:10:00Z")

    def test_wrong_repo_and_missing_module(self):
        old = state()
        old["repository"] = "other/repo"
        with self.assertRaises(ValueError):
            validate(old)
        old = state()
        old["modules"].pop("community_report")
        with self.assertRaises(ValueError):
            validate(old)

    def test_unrelated_mutation(self):
        old = state()
        new = reserve(old)
        new["weekly_report"] = "2026-W49"
        with self.assertRaises(ValueError):
            validate_reservation(old, new, "2026-12-02T22:10:00Z")


if __name__ == "__main__":
    unittest.main()
