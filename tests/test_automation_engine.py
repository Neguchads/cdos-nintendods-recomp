"""Deterministic v1.2 guardrails; synthetic observations, no GitHub writes."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from automation_engine import (REQUIRED_CHECKS, drift, finish, gate, health, initialize,
                               plan, reserve, retry, synchronize, transition, validate_engine)
from test_automation_state import state
from automation_state import REPO

NOW = "2026-12-02T22:10:00Z"
HEAD, BASE, MAIN = "a" * 40, "b" * 40, "c" * 40
URL = "https://github.com/" + REPO + "/pull/100"
OBS = {"development": BASE, "main": MAIN, "release": "v1.4.1",
       "release_assets": [{"name": "release.zip", "digest": "sha256:" + "d" * 64, "size": 10}],
       "observed_at": NOW}


def fixture():
    s = state()
    s["baseline"] = copy.deepcopy(OBS)
    return initialize(s)


def task(key="p", kind="merge", risk="docs_test", priority=1, dependencies=None):
    return {"key": key, "repository": REPO, "module": "pr_consolidation", "kind": kind,
            "risk": risk, "priority": priority, "dependencies": dependencies or [],
            "target": "PR 100", "branch": "development" if kind in {"merge", "reconcile"}
            else "automation/cdos-state" if kind == "state_sync" else "read_only",
            "head": HEAD, "base": BASE, "due_at": NOW}


def evidence():
    return {"head": HEAD, "base": BASE, "rollback": BASE,
            "scope_reviewed": True, "license_reviewed": True, "security_reviewed": True,
            "merge_candidate_verified": True, "rules_satisfied": True, "no_blocking_reviews": True,
            "review": "maintainer_assisted", "additional_required_checks": [],
            "checks": {name: {"head": HEAD, "status": "completed", "conclusion": "success"}
                       for name in REQUIRED_CHECKS}}


def receipt(**extra):
    return {"verified": True, "sha": HEAD, "url": URL, "reason": "verified synthetic result", **extra}


def active():
    return reserve(fixture(), task(), OBS, evidence(), "run-1", NOW)


class EngineTests(unittest.TestCase):
    def test_migration_preserves_v11_history(self):
        old = state()
        old["tasks"]["history"] = {"outcome": "done"}
        new = initialize(old)
        self.assertEqual(new["policy"], "1.1")
        self.assertEqual(new["tasks"], old["tasks"])
        self.assertNotIn("engine", old)
        self.assertEqual(initialize(new), new)

    def test_dependency_priority_budget_and_human_block(self):
        s = fixture()
        blocked = task("manual", priority=0)
        blocked["human_blocked"] = True
        candidates = [task("c", priority=3), task("a", priority=0), task("b", priority=1),
                      task("waiting", priority=0, dependencies=["a"]), blocked, task("d", priority=2)]
        result = plan(s, candidates, NOW)
        self.assertEqual(result["selected"], ["a", "b", "d"])
        self.assertEqual(result["blocked"]["waiting"], "dependency pending")
        self.assertIn("manual", result["blocked"])
        s["tasks"]["a"] = {"outcome": "done"}
        self.assertEqual(plan(s, candidates, NOW)["selected"][0], "waiting")
        s["run"]["used"] = 3
        self.assertEqual(plan(s, candidates, NOW)["selected"], [])

    def test_cycles_unknown_dependencies_and_duplicates(self):
        for candidates in ([task("a", dependencies=["b"]), task("b", dependencies=["a"])],
                           [task("a", dependencies=["missing"])], [task("a"), task("a")]):
            with self.subTest(candidates=candidates), self.assertRaises(ValueError):
                plan(fixture(), candidates, NOW)

    def test_exact_head_check_and_base(self):
        t, e = task(), evidence()
        self.assertTrue(gate(t, OBS, e)["allowed"])
        e["checks"][next(iter(REQUIRED_CHECKS))]["head"] = MAIN
        self.assertFalse(gate(t, OBS, e)["allowed"])
        e = evidence()
        e["additional_required_checks"] = ["external review gate"]
        self.assertFalse(gate(t, OBS, e)["allowed"])
        self.assertFalse(gate(t, dict(OBS, development=MAIN), evidence())["allowed"])

    def test_prohibited_branch_and_repo(self):
        for changes in ({"branch": "main"}, {"repository": "other/repo"}):
            with self.assertRaises(ValueError):
                gate(dict(task(), **changes), OBS, evidence())

    def test_runtime_needs_independent_review_windows_human(self):
        t, e = task(risk="runtime"), evidence()
        self.assertFalse(gate(t, OBS, e)["allowed"])
        e["review"] = "independent"
        e["windows_build"] = {"head": HEAD, "result": "pass", "url": URL}
        self.assertFalse(gate(t, OBS, e)["allowed"])
        e["human_qa"] = {"human": True, "head": HEAD, "result": "pass", "reviewer": "reviewer",
                         "environment": "Windows", "procedure": "physical controller test",
                         "date": "2026-12-02", "url": URL}
        self.assertTrue(gate(t, OBS, e)["allowed"])
        e["human_qa"]["head"] = MAIN
        self.assertFalse(gate(t, OBS, e)["allowed"])

    def test_state_machine_and_registry(self):
        s = active()
        self.assertEqual(s["run"]["used"], 1)
        with self.assertRaises(ValueError):
            finish(s, "run-1", NOW, "done", receipt())
        with self.assertRaises(ValueError):
            transition(s, "run-1", NOW, "verifying")
        s = transition(s, "run-1", NOW, "running")
        s = transition(s, "run-1", NOW, "verifying")
        s = finish(s, "run-1", NOW, "done", receipt())
        self.assertIsNone(s["run"]["in_flight"])
        self.assertEqual(s["engine"]["evidence"]["p"]["head"], HEAD)
        self.assertEqual(s["tasks"]["p"]["outcome"], "done")
        self.assertEqual(s["modules"]["pr_consolidation"], NOW)
        self.assertEqual(plan(s, [task()], NOW)["selected"], [])
        validate_engine(s)

    def test_transient_retry_dead_letter_and_circuit(self):
        s = transition(active(), "run-1", NOW, "running")
        with self.assertRaises(ValueError):
            retry(s, "run-1", NOW, {"transient": True})
        s = retry(s, "run-1", NOW, {"transient": True, "mutation_absent": True,
                                     "corrected_evidence_verified": True, "url": URL})
        self.assertEqual(s["run"]["used"], 1)
        s = transition(s, "run-1", NOW, "running")
        with self.assertRaises(ValueError):
            retry(s, "run-1", NOW, {"transient": True, "mutation_absent": True,
                                     "corrected_evidence_verified": True, "url": URL})
        s = finish(s, "run-1", NOW, "failed", receipt())
        self.assertEqual(s["tasks"]["p"]["outcome"], "dead_letter")
        self.assertEqual(s["circuit"]["status"], "open")
        self.assertIn("p", s["engine"]["dead_letter"])
        self.assertEqual(plan(s, [task("q")], NOW)["selected"], [])

    def test_critical_failure_blocks_immediately(self):
        s = finish(active(), "run-1", NOW, "failed", receipt(critical=True))
        self.assertEqual(s["circuit"]["status"], "open")

    def test_drift_and_reserved_synchronization(self):
        s = fixture()
        obs = copy.deepcopy(OBS)
        obs["release"] = "v1.4.2"
        obs["release_assets"][0]["digest"] = "sha256:" + "e" * 64
        self.assertTrue(drift(s, obs)["release_audit_due"])
        with self.assertRaises(ValueError):
            synchronize(s, obs, "run-1", NOW)
        t = dict(task("sync", kind="state_sync"), head=BASE, base=MAIN)
        s = reserve(s, t, obs, {"head": BASE, "base": MAIN}, "run-1", NOW)
        s = synchronize(s, obs, "run-1", NOW)
        self.assertEqual(s["baseline"]["release"], "v1.4.2")
        self.assertEqual(s["baseline"]["release_evidence"], "github_asset_metadata_only")
        self.assertFalse(drift(s, obs)["release_audit_due"])

    def test_health_and_expired_lease(self):
        s = fixture()
        self.assertEqual(health(s, NOW)["remaining"], 3)
        self.assertIn("expired_lease_requires_human_recovery", health(s, "2026-12-02T23:01:00Z")["reasons"])
        self.assertEqual(plan(s, [task()], "2026-12-02T23:01:00Z")["selected"], [])
        with self.assertRaises(ValueError):
            reserve(s, task(), OBS, evidence(), "other", NOW)

    def test_unverified_receipt_rejected(self):
        s = transition(transition(active(), "run-1", NOW, "running"), "run-1", NOW, "verifying")
        with self.assertRaises(ValueError):
            finish(s, "run-1", NOW, "done", receipt(verified=False))


if __name__ == "__main__":
    unittest.main()
