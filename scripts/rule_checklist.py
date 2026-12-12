"""Render requested guardian rule results in catalog order from a v1 report."""

import argparse
import json
import re
import sys
from pathlib import Path


try:
    ROOT = Path(__file__).resolve().parents[1]
except PermissionError:
    # Windows may allow reads but deny handle resolution in a read-only install.
    ROOT = Path(__file__).absolute().parents[1]
CATALOG = ROOT / "references" / "web-invariants.md"
TARGET = "WEB"
STATUS = {
    "PASS": "通过",
    "FAIL": "发现问题",
    "NOT_APPLICABLE": "不适用",
    "NOT_RUN": "未检查或缺证",
}
KIND = {"STATIC": "静态", "RUNTIME": "实测"}


def catalog_rules():
    rules = re.findall(r"^\|\s*(W-[A-Z]\d+)\s*\|", CATALOG.read_text(encoding="utf-8"), re.M)
    if not rules or len(set(rules)) != len(rules):
        raise ValueError("平台规则表为空或编号重复")
    return rules


def render(report, only=None):
    rules = catalog_rules()
    selected = set(rules if only is None else only)
    unknown = selected.difference(rules)
    if unknown:
        raise ValueError("规则表没有这些编号：" + ", ".join(sorted(unknown)))
    if not isinstance(report, dict) or report.get("target") != TARGET or not isinstance(report.get("evidence"), list):
        raise ValueError("需要本平台的 v1 报告及 evidence 数组")
    by_rule = {rule: [] for rule in rules if rule in selected}
    for item in report["evidence"]:
        if not isinstance(item, dict) or not isinstance(item.get("probeId"), str):
            raise ValueError("证据缺少 probeId")
        probe = item["probeId"]
        rule = probe.partition(".")[0]
        if rule not in by_rule:
            continue
        detail = item.get("detail")
        if item.get("status") not in STATUS or item.get("kind") not in KIND or not isinstance(detail, str) or not detail.strip():
            raise ValueError(f"{probe} 需要状态、证据类型和具体观察或原因")
        detail = " ".join(detail.splitlines()).strip().replace("|", r"\|")
        status = STATUS[item["status"]]
        kind = KIND[item["kind"]]
        by_rule[rule].append(f"| {rule} | {status} | {kind} | {detail} |")
    missing = [rule for rule, rows in by_rule.items() if not rows]
    if missing:
        raise ValueError("清单缺项：" + ", ".join(missing))
    return "\n".join(["| 规则 | 结果 | 依据 | 观察或原因 |", "| --- | --- | --- | --- |"]
                     + [row for rows in by_rule.values() for row in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="v1 JSON report for one package and target")
    parser.add_argument("--only", nargs="+", metavar="ID", help="rule IDs explicitly selected by the user")
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8-sig"))
        print(render(report, args.only))
        if not args.only:
            print("仅核对规则行。全量审查或全量验收请用 check_coverage.py 核对独立盘点。", file=sys.stderr)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
