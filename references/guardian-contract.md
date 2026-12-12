# 体验守卫报告 v1

按[目标路由](guardian-routing.md)为每个包与构建目标各记录一份 [v1 JSON](guardian-report.schema.json)。人读报告通常给主要发现、影响和未验部分，逐项要求另见下文。编排器用原始 JSON。目标待确认时先交付已有证据，标明验收未完成。

## 范围和证据

- 默认只读 `STATIC`。明确要求实测时用 `RUNTIME`，兼容本轮静态证据。「视觉验收」「全量验收」已明确要求实测。只要求静态时无需额外运行。目标已知但缺会话也要逐项记录未测。
- `schemaVersion` 为 1，`package` 用仓库相对路径或根包 `.`。每条 `evidence` 写稳定 `probeId`、`kind`、布尔 `required`、`status` 和 `detail`。同类探针按操作区分。已查记录文件行号或实际动作、观察与产物，实测和静态分开。
- `PASS` 和 `FAIL` 仅用于已查结论。确认无关时用 `NOT_APPLICABLE`、`required: false` 并说明原因。范围内应查未查或缺证用 `NOT_RUN`、`required: true`，写缺什么和补验条件，在 `blindspots` 列出具体影响，无缺口填空数组。
- 每个已证实问题在 `findings` 写规则编号、严重度、位置、触发条件与影响、最小修复，和同规则的失败证据对应。位置用相对路径和从 1 开始的行号，实测已证实但尚未定位才用 `null`。标题暗示的需求、未提供的代码与个人偏好不单独判缺陷。

常规评审沿用调用方格式。Matt 双轴中，仓库规范归 Standards，工单承诺及差异额外改变的行为归 Spec。两者都适用时引用同一位置分别说明。无明文依据但有改前、改后和影响证据的回归，在 Standards 标为“已证实的体验回归”。

## 逐项答复

1. 「全量审查」「全量验收」无需点名。先[独立盘点](coverage.md)目标应用全部入口，不能只看最近改动。指定包、页面、角色或流程只缩小对象范围。普通评审、只说全局扫描、仅点名、引用或否定口令时保持原格式。点名守卫并明确要清单也逐项答复。
2. 按[平台规则表](web-invariants.md)原顺序逐条判断。各编号至少一项静态证据，`probeId` 用「编号」或「编号.操作」。不同入口或状态有不同结论时分别记录。单独点选规则时仅需选定项。
3. 用临时文件校验。全量模式运行 `python -B scripts/check_coverage.py audit inventory.json report.json`，全量验收改用 `acceptance`，按盘点要求附注册页对照。仅要求规则表时用 `python -B scripts/rule_checklist.py report.json`，用户明确只要部分编号时才加 `--only W-B1 W-B2`。
4. 回复按包、端、检查范围及 `verdict` 分列。全量交付各类已查/应查、未覆盖项与原因、完整规则表及问题建议，不能把抽查写成全查。用户指定其他格式时保留逐项内容。

## 计算 verdict

按首个命中条件判定，始终保留未覆盖项。

1. 已证实核心操作受阻、权限暴露或可复现的数据错误，`BLOCKED (P0)`。
2. 有必查缺证、覆盖不全、无已执行的相关检查，或实测范围缺实际运行观察，`INCOMPLETE`。
3. 有已证实但仍可完成任务的体验损失，`NEEDS_POLISH (P1)`。
4. 其余在本次范围内 `PASS`。表格齐全不能代替证据。

只需核对指定实测操作时，使用本端的[实测放行脚本](../scripts/check_runtime_coverage.py)。按本次验收要求独立列出每个必测 ID，先校验 v1，每项只留一条必查实测记录。报告目标或规则前缀与平台不符时不放行。退出码 0 表示全部通过，1 未放行，2 输入错误。示例为另一次实测请求。

```sh
python scripts/check_runtime_coverage.py report.json --require W-D3.mouse-close --require W-D3.keyboard-restore
```

例如只要求 Web 的 W-B3 静态检查时，可交付以下单项报告。全量审查须覆盖完整规则表。

```json
{
  "schemaVersion": 1,
  "target": "WEB",
  "adapter": "BROWSER",
  "package": "apps/web",
  "scope": "STATIC",
  "verdict": "PASS",
  "findings": [],
  "evidence": [
    {
      "probeId": "W-B3.submit-lock",
      "kind": "STATIC",
      "required": true,
      "status": "PASS",
      "detail": "src/views/Order.vue:42 在提交入口检查 pending，且在异常和成功分支共用的 finally 中释放。"
    }
  ],
  "blindspots": []
}
```
