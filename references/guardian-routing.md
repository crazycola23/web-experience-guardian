# 按应用包与构建目标选守卫

结合当前任务、消费入口、构建命令和实际源码根判断。框架名、扩展名、同仓示例或产物里的配置只提供线索。

| 实际目标 | 报告 target / adapter |
| --- | --- |
| 浏览器应用、桌面 Web、静态 HTML 或普通 H5 | `WEB / BROWSER` |
| uni-app 的 H5 / web 构建 | `WEB / UNIAPP` |
| 微信原生小程序 | `MINIPROGRAM / WX_NATIVE` |
| uni-app 的 mp-weixin 构建 | `MINIPROGRAM / UNIAPP` |

- Monorepo 按应用包划分。微信原生按 `miniprogramRoot` 找源码。uni-app 查构建脚本、`pages.json`、条件编译和实际引用，生成的 `app.json` 不改变适配器。其他平台和纯后端跳过。
- 全量审查与全量验收自动选择相应守卫。跨端按包和目标分别盘点、留证、出清单和结论。普通改动只查受影响路径，两端共用且行为一致的文案可汇报一次。
- 先查上下文能否确定范围。仍有影响结论的歧义时只问一次。包、目标或适配器未确认前可交付已知证据并标明验收未完成，确认后再出 v1 报告。已知目标只缺运行会话时，按[报告协议](guardian-contract.md)标未测。
