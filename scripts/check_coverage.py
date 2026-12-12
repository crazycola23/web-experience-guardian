"""Reconcile a v1 report with an independent, scoped inventory (Python 3.8+)."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
import re
import sys

import rule_checklist as checklist


STATIC = ("page", "role", "flow", "entry")
LIVE = ("visual", "task")
MODES = {"audit": STATIC, "acceptance": STATIC + LIVE, "visual": ("visual",), "tasks": ("task",)}
LABEL = dict(page="页面", role="角色", flow="流程", entry="条件入口", visual="截图场景", task="实测任务")
TARGET = checklist.TARGET


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def registered_pages(path):
    """Read a scoped router export, or a native/compiled uni-app page registry."""
    data = read(path)
    if isinstance(data, list):
        require(all(text(item) for item in data), "路由导出应为路径字符串数组")
        return set(data)
    require(isinstance(data, dict) and isinstance(data.get("pages"), list),
            "请提供有效的注册页配置或路径数组")

    def paths(pages, root=""):
        require(isinstance(pages, list), "pages 应为数组")
        for page in pages:
            page = page.get("path") if isinstance(page, dict) else page
            require(text(page), "页面缺少 path")
            yield (root.strip("/") + "/" + page.lstrip("/")).lstrip("/")

    result = set(paths(data["pages"]))
    for key in ("subPackages", "subpackages"):
        groups = data.get(key, [])
        require(isinstance(groups, list), "分包配置应为数组")
        for group in groups:
            require(isinstance(group, dict) and text(group.get("root")), "分包缺少 root")
            result.update(paths(group.get("pages"), group["root"]))
    return result


def image_present(directory, image):
    # Only inspect local capture files next to the inventory. Never fetch URLs.
    if not text(image) or re.search(r"[/\\:]", image) or image in (".", ".."):
        return False
    path = directory / image
    try:
        if path.is_symlink() or not path.is_file():
            return False
        with path.open("rb") as capture:
            header = capture.read(32)
        return len(header) == 32 and (
            header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") or
            header.startswith(b"\xff\xd8\xff") or
            (header.startswith(b"RIFF") and header[8:12] == b"WEBP"))
    except (OSError, ValueError):
        return False


def plan_items(plan, mode, rules):
    groups = MODES[mode]
    require(text(plan.get("selection")), "缺少独立盘点范围 selection")
    require(isinstance(plan.get("items"), list), "缺少盘点 items 数组")
    unknown, none = plan.get("unknown", {}), plan.get("none", {})
    for mapping in (unknown, none):
        require(isinstance(mapping, dict) and set(mapping) <= set(groups)
                and all(text(v) for v in mapping.values()), "盘点类别或原因无效")
    require(set(none) <= {"entry"} and not set(none).intersection(unknown),
            "只可在确认没有条件入口时声明 none.entry")
    buckets = {key: [] for key in groups}
    ids, labels, images = set(), set(), set()
    for item in plan["items"]:
        require(isinstance(item, dict), "盘点项必须是对象")
        uid, label, checks = item.get("id"), item.get("label"), item.get("rules")
        require(text(uid) and re.fullmatch(r"[a-z]+\.[\w-]+", uid) and uid not in ids,
                "盘点 id 无效或重复 " + str(uid))
        group = uid.partition(".")[0]
        require(group in groups and group not in none, "盘点类别冲突 " + uid)
        require(text(label) and text(item.get("source")) and (group, label.strip()) not in labels,
                "缺少来源、名称或名称重复 " + uid)
        require(isinstance(checks, list) and checks and all(text(r) and r in rules for r in checks)
                and len(set(checks)) == len(checks), "盘点规则无效 " + uid)
        if group == "visual":
            image = item.get("image")
            require(text(image) and image.casefold() not in images, "每个截图场景需独立的 image 文件名")
            images.add(image.casefold())
        buckets[group].append(item)
        ids.add(uid)
        labels.add((group, label.strip()))
    return buckets, unknown, none


def inspect_report(report, plan, rules):
    require(isinstance(report, dict) and isinstance(plan, dict), "盘点和报告均须为 JSON 对象")
    require(report.get("schemaVersion") == 1 and report.get("target") == TARGET, "需要本端 v1 报告")
    for key in ("target", "adapter", "package"):
        require(text(plan.get(key)) and plan[key] == report.get(key), "盘点与报告归属不符 " + key)
    require(plan["adapter"] in ("UNIAPP", "BROWSER" if TARGET == "WEB" else "WX_NATIVE"),
            "适配器不适用于当前平台")
    require(report.get("scope") in checklist.KIND and isinstance(report.get("evidence"), list)
            and isinstance(report.get("findings"), list) and isinstance(report.get("blindspots"), list),
            "先按 v1 Schema 检查报告")
    index = {}
    for e in report["evidence"]:
        require(isinstance(e, dict) and text(e.get("probeId")) and text(e.get("detail"))
                and isinstance(e.get("required"), bool) and e.get("status") in checklist.STATUS
                and e.get("kind") in checklist.KIND, "无效证据，请检查 v1 字段")
        probe, kind = e["probeId"], e["kind"]
        require(report["scope"] == "RUNTIME" or kind == "STATIC", "静态报告混入实测记录")
        require(probe.partition(".")[0] in rules or probe.startswith("inventory."),
                "未识别的本端规则 " + probe)
        require((probe, kind) not in index, "同类证据重复，请按操作区分 " + probe)
        require(e["status"] != "NOT_APPLICABLE" or not e["required"], "必查项不能标为不适用 " + probe)
        index[probe, kind] = e
    issues = set()
    for f in report["findings"]:
        require(isinstance(f, dict) and f.get("severity") in ("P0", "P1")
                and f.get("ruleId") in rules, "无效发现")
        issues.add(f["ruleId"])
    failed = {probe.partition(".")[0] for (probe, _), e in index.items() if e["status"] == "FAIL"}
    require(issues == failed, "发现和 FAIL 证据须按规则对应")
    return index


def evaluate(mode, plan, report, directory, registry=None):
    rules = checklist.catalog_rules()
    index = inspect_report(report, plan, rules)
    groups, unknown, none = plan_items(plan, mode, rules)
    messages, gaps, seen = [], [], set()
    full = mode in ("audit", "acceptance")
    table = ""
    if full:
        try:
            table = checklist.render(report)
        except ValueError as exc:
            gaps.append(str(exc))
    if mode != "audit" and report["scope"] != "RUNTIME":
        gaps.append("验收需要 RUNTIME 报告，未执行的实测也要逐项记录")
    if registry is not None:
        require(full, "注册页只适用于全量模式")
    if full and table:
        static = {probe.partition(".")[0] for probe, kind in index if kind == "STATIC"}
        missing = [r for r in rules if r not in static]
        if missing:
            gaps.append("缺少逐项静态记录 " + ", ".join(missing))
    for group, items in groups.items():
        kind = "RUNTIME" if group in LIVE else "STATIC"
        count = 0
        for item in items:
            missing = []
            for rule in item["rules"]:
                probe = rule + "." + item["id"]
                key = (probe, kind)
                seen.add(key)
                entry = index.get(key)
                if not entry or not entry["required"]:
                    missing.append(probe + " 缺少必查 " + kind + " 证据")
                elif entry["status"] not in ("PASS", "FAIL"):
                    missing.append(probe + " " + entry["detail"])
                elif group == "visual" and (item["image"] not in entry["detail"]
                                           or not image_present(directory, item["image"])):
                    missing.append(probe + " 缺少对应的截图文件或证据引用 " + item["image"])
            if missing:
                gaps.append("{} [{}] {}".format(item["label"], item["source"], "；".join(missing)))
            else:
                count += 1
        total = len(items)
        if group == "page" and registry is not None:
            listed = {item["label"] for item in items}
            for path in sorted(registry - listed):
                gaps.append("注册页未纳入盘点 " + path)
            for path in sorted(listed - registry):
                gaps.append("盘点页面不在给定注册范围 " + path)
            total = len(listed | registry)
        if group in unknown or (not items and group not in none):
            reason = unknown.get(group, "未独立确认范围")
            key = ("inventory." + group, kind)
            seen.add(key)
            marker = index.get(key, {})
            if not (marker.get("required") and marker.get("status") == "NOT_RUN"):
                reason += "，需补记 " + key[0] + " 必查 NOT_RUN"
            gaps.append(LABEL[group] + "总数未知，" + reason)
            amount = "已查 {}，已识别 {}，总数未知".format(count, total)
        elif group in none:
            amount = "0/0，" + none[group]
        else:
            amount = "{}/{}".format(count, total)
        messages.append(LABEL[group] + " " + amount)
    for key, e in index.items():
        in_scope = e["required"] or (full and key[1] == "STATIC")
        if key not in seen and in_scope and e["status"] == "NOT_RUN":
            gaps.append(key[0] + " " + e["detail"])
    if not any(e["status"] in ("PASS", "FAIL") and
               (report["scope"] == "STATIC" or e["kind"] == "RUNTIME") for e in index.values()):
        gaps.append("缺少本次范围内已执行的观察")
    if any(f["severity"] == "P0" for f in report["findings"]):
        verdict = "BLOCKED (P0)"
    elif gaps:
        verdict = "INCOMPLETE"
    elif report["findings"]:
        verdict = "NEEDS_POLISH (P1)"
    else:
        verdict = "PASS"
    messages.insert(0, "{} / {} / {} / {}".format(plan["package"], TARGET, plan["adapter"], plan["selection"]))
    messages.extend("NOT_RUN · " + gap for gap in gaps)
    if gaps and not report["blindspots"]:
        messages.append("请在 blindspots 中说明覆盖缺口")
    if report.get("verdict") != verdict:
        messages.append("原报告结论不一致，请补证或订正 " + str(report.get("verdict")))
    messages.append("覆盖核对结论 " + verdict)
    if table:
        messages.extend(("", table))
    return verdict, "\n".join(messages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--pages", type=Path, help="scoped JSON path array or resolved app.json/pages.json")
    args = parser.parse_args()
    try:
        report = read(args.report)
        registry = registered_pages(args.pages) if args.pages else None
        verdict, output = evaluate(args.mode, read(args.inventory), report, args.inventory.parent, registry)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, "无法核对覆盖范围，{}\n".format(exc))
    print(output)
    return 0 if verdict == report.get("verdict") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
