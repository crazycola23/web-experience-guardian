---
name: web-experience-guardian
description: 浏览器 Web、桌面 Web 与移动 H5 的体验守卫。开发、原型、重构和评审 Web UI 时静默应用相关约束。用户点名 Web 体验评审时输出守卫报告，明确要求浏览器实测时才执行运行时探针。微信小程序构建由小程序守卫处理。
---

# Web 体验守卫

实现时按当前用户的任务选择信息和操作。评审时，布局偏好可作建议；认定缺陷须写清受影响的用户、触发条件与后果。涉及工作列表，先查[滚动与筛选](references/interface-restraint.md#scroll-architecture--sticky-boundary-standard)。

新增页面、润色层级或改写界面文案时，按[文案取舍与出现时机](references/interface-restraint.md#page-header-restraint)决定哪些信息此刻值得读。高频工作台默认只留页标题；低频背景可以省略。涉及金额、状态、错误或正式告知时，同时核对 [W-A2](references/web-invariants.md)。

先按[目标路由](references/guardian-routing.md)确定本次改动服务的应用包和构建目标。此入口处理浏览器及 uni-app H5；同一次变更涉及多个运行时，按目标分别评估。

## 各阶段如何使用

- **规划、原型、实现、修复**：从本次变更挑出有关的 W 规则，静默用于方案、代码和既有验证。普通交付沿用用户要求的格式。
- **常规代码评审**：沿用调用方已有格式。使用 Matt 双轴时，仓库规范归 Standards，工单承诺和差异额外改变的行为归 Spec。有改前、改后及用户影响证据，而两轴均无明文依据的，在 Standards 标为“已证实的体验回归”，写清影响。两轴各有依据时引用同一定位，分别写结论。
- **点名体验评审**：默认只读。按[统一报告契约](references/guardian-contract.md)输出完整报告，区分静态发现、实测结果和尚待验证的影响。修复需要用户明确要求。
- **点名浏览器实测**：只有用户明确要求浏览器操作、截图或运行时验证时，才读取[浏览器探针](references/browser-probe-protocol.md)，按要求的范围执行。仅要求体验评审时使用静态证据。

## 按改动查规则

从[Web 规则表](references/web-invariants.md)选适用编号。W-A1～A3 管布局、视觉与溢出，W-B1～B3 管加载与交互反馈，W-C1～C3 管权限、数据与路由，W-D1～D3 管异常、恢复与键盘对话框。

沿用产品已有的组件、语义和任务路径。优先修复用户无法完成任务、误操作、丢失上下文等可说明后果的问题；保留经授权的业务规则、权限边界与数据含义。
