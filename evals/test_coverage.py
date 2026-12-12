"""Offline regression tests for either installed Guardian. No project data required."""

from copy import deepcopy
from pathlib import Path
import base64
import json
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / "scripts"))
import check_coverage as coverage
import check_runtime_coverage as runtime
import rule_checklist as checklist


class CoverageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.rules = checklist.catalog_rules()
        identity = dict(package="apps/shop", adapter="UNIAPP", target=checklist.TARGET)
        self.plan = dict(identity, selection="shop", items=[])
        self.report = dict(identity, schemaVersion=1, scope="STATIC", verdict="PASS",
                           evidence=[], findings=[], blindspots=[])
        for rule in reversed(self.rules):
            self.report["evidence"].append(dict(probeId=rule + ".home", required=True,
                                                 kind="STATIC", status="PASS", detail="Home:1"))
        for uid in ("page.home", "page.orders", "role.visitor", "role.staff", "flow.open", "entry.edit"):
            self.add(uid)

    def add(self, uid):
        rule = self.rules[0]
        item = dict(id=uid, label=uid.split(".")[1], rules=[rule], source="routes:12")
        live = uid.split(".")[0] in coverage.LIVE
        evidence = dict(probeId=rule + "." + uid, kind="RUNTIME" if live else "STATIC",
                        status="PASS", required=True, detail=item["label"] + " observed")
        if uid.startswith("visual."):
            item["image"] = item["label"] + ".png"
            evidence["detail"] += " " + item["image"]
        self.plan["items"].append(item)
        self.report["evidence"].append(evidence)
        return evidence

    def check(self, verdict="INCOMPLETE", mode="audit", pages=None):
        result, output = coverage.evaluate(mode, self.plan, self.report, self.folder, pages)
        self.assertEqual(result, verdict, output)
        return output

    def test_complete_and_catalog_order(self):
        result = self.check("PASS", pages={"home", "orders"})
        self.assertIn("页面 2/2", result)
        self.assertIn("角色 2/2", result)
        self.assertEqual(checklist.render(self.report).splitlines()[2].split("|")[1].strip(), self.rules[0])

    def test_home_only_has_all_rows_but_not_coverage(self):
        self.report["evidence"] = self.report["evidence"][:len(self.rules) + 1]
        checklist.render(self.report)
        out = self.check()
        self.assertIn("页面 1/2", out)
        for missing in ("page.orders", "role.staff", "flow.open", "entry.edit"):
            self.assertIn(missing, out)

    def test_missing_role_and_missing_rule_are_distinct(self):
        staff = self.report["evidence"].pop(-3)
        self.assertIn("角色 1/2", self.check())
        self.report["evidence"].append(staff)
        self.report["evidence"].pop(0)
        self.assertIn("清单缺项", self.check())

    def test_narrow_scope_needs_all_rules_but_only_selected_objects(self):
        self.plan["selection"] = "orders / staff"
        self.plan["items"] = [x for x in self.plan["items"] if x["id"] not in ("page.home", "role.visitor")]
        self.report["evidence"] = [x for x in self.report["evidence"]
                                   if not x["probeId"].endswith((".page.home", ".role.visitor"))]
        result = self.check("PASS", pages={"orders"})
        self.assertIn("页面 1/1", result)
        self.assertIn("角色 1/1", result)
        self.assertIn(self.rules[-1], result)

    def test_extra_routes_and_subpackages(self):
        path = self.folder / "pages.json"
        for value in (["home", "orders", "shop/detail"],
                      {"pages": ["home", "orders"], "subpackages": [{"root": "shop/", "pages": ["detail"]}]},
                      {"pages": [{"path": "home"}, {"path": "orders"}],
                       "subPackages": [{"root": "shop", "pages": [{"path": "detail"}]}]}):
            path.write_text(json.dumps(value), encoding="utf-8")
            out = self.check(pages=coverage.registered_pages(path))
            self.assertIn("页面 2/3", out)
            self.assertIn("shop/detail", out)

    def test_unknown_and_absent_categories_never_pass_silently(self):
        self.plan["unknown"] = {"role": "dynamic permission source missing"}
        self.report["evidence"].append(dict(probeId="inventory.role", kind="STATIC",
                                            status="NOT_RUN", required=True, detail="unknown ACL"))
        out = self.check()
        self.assertIn("总数未知", out)
        self.assertNotIn("角色 2/2", out)
        self.assertIn("dynamic permission source missing", out)
        self.plan["items"] = self.plan["items"][:-1]
        self.assertIn("条件入口总数未知", self.check())

    def test_no_conditional_entry_with_reason(self):
        self.plan["items"].pop()
        self.report["evidence"].pop()
        self.plan["none"] = {"entry": "no conditional links in pages or role config"}
        self.assertIn("条件入口 0/0", self.check("PASS"))

    def test_skipped_optional_or_irrelevant_evidence_cannot_cover_required_work(self):
        item = self.report["evidence"][-1]
        for status, required in (("NOT_RUN", True), ("NOT_APPLICABLE", False), ("PASS", False)):
            item.update(status=status, required=required, detail="no access")
            self.assertIn("entry.edit", self.check())

    def test_findings_count_as_checked_and_p0_outranks_gaps(self):
        self.report["evidence"][-1]["status"] = "FAIL"
        self.report["findings"] = [dict(ruleId=self.rules[0], severity="P1", location=None,
                                        problem="action obscured", fix="adjust layout")]
        self.assertIn("条件入口 1/1", self.check("NEEDS_POLISH (P1)"))
        self.report["evidence"].pop(-2)
        self.check()
        self.report["findings"][0]["severity"] = "P0"
        self.assertIn("flow.open", self.check("BLOCKED (P0)"))

    def test_reject_wrong_identity_duplicates_and_invalid_rules(self):
        for key in ("adapter", "package", "target"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                coverage.evaluate("audit", dict(self.plan, **{key: "wrong"}), self.report, self.folder)
        self.plan["items"].append(deepcopy(self.plan["items"][0]))
        with self.assertRaises(ValueError):
            self.check()
        self.plan["items"].pop()
        self.plan["items"][0]["rules"] = ["X-A1"]
        with self.assertRaises(ValueError):
            self.check()

    def test_runtime_requires_both_artifact_and_task(self):
        self.report["scope"] = "RUNTIME"
        shot = self.add("visual.narrow")
        task = self.add("task.resume")
        self.assertIn("narrow.png", self.check(mode="acceptance"))
        file = self.folder / "narrow.png"
        file.write_bytes(b"not an image" * 5)
        self.check(mode="acceptance")
        file.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="))
        self.check("PASS", "acceptance")
        shot["detail"] = "missing reference"
        self.check(mode="acceptance")
        shot["detail"] = "narrow.png"
        task["kind"] = "STATIC"
        self.assertIn("task.resume", self.check(mode="acceptance"))
        task.update(kind="RUNTIME", status="NOT_RUN", detail="no test account")
        self.assertIn("no test account", self.check(mode="acceptance"))

    def test_visual_only_and_tasks_only_do_not_require_all_rules(self):
        for mode, uid in (("visual", "visual.home"), ("tasks", "task.open")):
            self.plan["items"] = []
            self.report.update(scope="RUNTIME", evidence=[])
            proof = self.add(uid)
            proof.update(status="NOT_RUN", detail="no session")
            self.assertIn("no session", self.check(mode=mode))
            if mode == "tasks":
                proof.update(status="PASS", detail="back restored order 123")
                self.check("PASS", mode)

    def test_full_audit_cannot_hide_unchecked_rule_as_optional(self):
        missed = self.report["evidence"][0]
        missed.update(required=False, status="NOT_RUN", detail="unavailable source")
        self.assertIn("unavailable source", self.check())

    def test_legacy_runtime_rejects_foreign_target_and_probe(self):
        first = self.rules[0]
        foreign = "M-A1" if checklist.TARGET == "WEB" else "W-A1"
        live = self.add("task.submit")
        self.report.update(scope="RUNTIME")
        self.assertEqual(runtime.coverage_errors(self.report, [live["probeId"]]), [])
        other = "MINIPROGRAM" if checklist.TARGET == "WEB" else "WEB"
        self.assertTrue(runtime.coverage_errors(dict(self.report, target=other), [live["probeId"]]))
        live["probeId"] = live["probeId"].replace(first, foreign)
        self.assertTrue(runtime.coverage_errors(self.report, [live["probeId"]]))

    def test_legacy_single_rule_report(self):
        doc = (checklist.ROOT / "references" / "guardian-contract.md").read_text(encoding="utf-8")
        sample = json.loads(doc.split(chr(96) * 3 + "json")[1].split(chr(96) * 3)[0])
        pick = sample["evidence"][0]["probeId"].split(".")[0]
        self.assertIn(pick, checklist.render(sample, [pick]))
        with self.assertRaises(ValueError):
            checklist.render(sample)


if __name__ == "__main__":
    unittest.main()
