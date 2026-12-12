# 独立盘点与证据核对

## 先确定应查对象

每个包和构建端单独建临时 `inventory.json`。先从业务事实盘点，保留来源，再开始检查。不要由已查记录倒推应查范围，也不要因缺证删掉对象。范围变化按来源修订。

- **页面**　从注册路由、懒加载、菜单、直达链接及实际入口查页面。uni-app 以 H5 实际生效分支为准。限定范围时仅选范围内对象。
- **角色、流程、条件入口**　`role` 记录实际使用者，`flow` 记录用户目标。公开单页可查访客阅读，单屏工具可查用户换算，无需虚构账号或交易。沿权限定义、导航、开关和模板分支查条件入口，行为随权限变化时区分角色。各对象只关联适用规则，避免页面与规则全组合。

以下为限定范围的盘点示例。每项有唯一 `类别.短名`、同类唯一的名称、来源和必查规则。页面名称使用注册路径，无注册路由时用实际入口路径。

```json
{
  "package": "apps/shop", "target": "WEB", "adapter": "BROWSER",
  "selection": "店员订单页",
  "items": [
    {"id":"page.orders","label":"/orders","source":"router.ts:8","rules":["W-A2"]},
    {"id":"role.staff","label":"店员","source":"roles.ts:9","rules":["W-C1"]},
    {"id":"flow.open","label":"打开订单","source":"Orders.vue:12","rules":["W-C3"]},
    {"id":"entry.edit","label":"仅可编辑时显示","source":"Orders.vue:18","rules":["W-C1"]}
  ]
}
```

仅在确认无条件入口时，可省去该类项目并在顶层写 `"none":{"entry":"路由和模板均无条件分支"}`。总数未知时保留已知项，另写 `"unknown":{"role":"动态授权表不可见"}`，并在报告中记必查 `inventory.role` 为 `NOT_RUN`。其他类别同理。报告已查数、已识别数和总数未知，不能外推百分比。

## 再核对实际证据

每个对象的每条必查规则在 [v1 报告](guardian-contract.md) 中留一项 `required: true` 的证据，`probeId` 为「规则编号.对象 ID」，如 `W-A2.page.orders`。细节写该对象的位置、动作与结果。不同状态另分 ID。其余规则按原清单记录。

| 模式 | 盘点和证据 |
| --- | --- |
| `audit` 全量审查 | 全部静态规则行，加 `page`、`role`、`flow`、`entry` 四类静态对象 |
| `visual` 视觉验收 | 只列 `visual` 实测场景，每个尺寸和状态独立取证 |
| `tasks` 关键流程实测 | 只列 `task` 实测路径，按角色与恢复情境区分 |
| `acceptance` 全量验收 | 同一盘点和报告同时包含以上三项要求 |

实测项使用 `RUNTIME`。示例为 `{"id":"visual.narrow","label":"订单窄屏空态","source":"项目支持尺寸","rules":["W-A2"],"image":"orders-empty.png"}` 和 `{"id":"task.retry","label":"店员中断恢复","source":"订单流程","rules":["W-D2"]}`。预先为每个截图场景分配独立文件名，获准的实际 PNG、JPEG 或 WebP 放在盘点文件旁，证据 `detail` 引用文件名。没有截图保留该项及未测原因。使用隔离数据，交付前检查敏感信息。

## 执行

在技能目录运行，替换为实际模式和临时文件路径。可用路由器导出的 JSON 路径数组或解析后的 uni-app pages.json 对照。全量模式有独立注册清单时传 `--pages`，限定范围时先筛到相同范围。带条件编译、注释或动态分支的原始文件不能当作确定的 JSON 清单。

```sh
python -B scripts/check_coverage.py audit inventory.json report.json --pages routes.json
python -B scripts/check_coverage.py acceptance inventory.json report.json
```

[覆盖脚本](../scripts/check_coverage.py)在全量模式复用[清单脚本](../scripts/rule_checklist.py)。按类别输出已查/应查与缺口。对象的必查证据均为 `PASS` 或 `FAIL` 才算已查。有缺项先补查，受阻则在报告补 `NOT_RUN`、具体原因和 `blindspots`，按优先级修正结论再跑。脚本不改报告。退出码 0 表示通过，1 表示未通过或结论不一致，2 表示输入错误。

兼容原 v1。旧报告可继续展示规则行，单独的规则表不能证明全量覆盖。脚本核对归属、编号、证据状态和截图文件头，盘点完整性、画面内容与操作真实性仍需回看来源。
