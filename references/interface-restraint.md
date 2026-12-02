# Interface Restraint

Use this reference when a page feels busy, demo-like, over-explained, over-carded, over-colored, or artificially scrollable.

## Core test

For every visible element ask:

> What unique user job does this perform?

Useful jobs include understanding state, making a decision, completing a task, preventing an error, recovering from a problem, or communicating necessary business information.

If removing an element leaves the workflow equally understandable, removal is usually preferable.

## Content gate

Reject visible content whose primary purpose is to explain the implementation rather than help the user.

Do not expose normal users to:

- debug state;
- internal enum/token/component names;
- framework or API implementation details;
- temporary migration or fallback labels;
- test controls;
- AI reasoning or implementation commentary.

Do not invent production data to avoid an empty state.

## Avoid AI-demo bloat

Common symptoms:

- welcome hero on an operational screen;
- several KPI cards with no decision value;
- decorative gradients and icons with no functional role;
- Card inside Card inside Card;
- rounded cards with thick colored left borders (`border-left: 3px/4px solid`);
- title + section title + card title repeating the same concept;
- explanatory paragraphs compensating for unclear interaction;
- green "Normal / Compliant / Active" badges and green progress bars on every passing item;
- status badges on information that is already obvious;
- many identical primary-looking buttons.

Prefer fixing hierarchy, grouping, naming, spacing, or workflow first.

## Surface & border restraint

Cards, panels, borders, badges, dividers, icons, shadows, buttons, and colored surfaces all consume attention.

Before adding a surface, ask whether whitespace, typography, alignment, grid, or a divider would communicate the relationship more clearly with less visual noise.

Cards should represent meaningful grouping or interaction surfaces, not become the default wrapper for every section.

**Avoid thick colored side-borders on rounded cards:** Applying `border-left: 3px solid` or `4px solid` to a container with `border-radius` creates crescent-shaped corner artifacts and visual clutter when stacked in a list. Use a uniform `1px solid` border on the card and express severity or category inside the card via a compact status pill, icon, or dot.

## Color semantics & "Normal is Silent"

Color in operational interfaces must have stable meaning and clear visual priority:

1. **Separate status semantic colors from categorical chart colors:**
   - **Status colors** (green / amber / red) communicate compliance, risk, or urgency.
   - **Categorical colors** distinguish categories in distribution bars, legends, or breakdowns.
   - Do not reuse traffic-light status colors inside categorical charts, or the eye will confuse category membership with pass/fail status.
   - When a categorical chart has 4–8 categories, do not rely on a single hue with stepped opacity (which makes adjacent categories hard to tell apart). Use a muted multi-hue palette (e.g., slate teal, indigo blue, plum violet, cyan, warm ochre, neutral slate, magenta) that remains distinct while staying lower in saturation than alert badges.

2. **Practice "Normal is Silent" (正常静默):**
   - When 80%+ of items are compliant, valid, or normal, attaching green badges and green progress bars to every passing row floods the screen with chromatic noise and weakens real warnings.
   - Keep normal/compliant items visually neutral (plain text or a quiet neutral pill). Reserve chromatic highlights exclusively for warnings, expirations, missing requirements, and errors.

3. **Keep progress bars single-duty:**
   - Do not make a progress bar simultaneously carry numeric ratio AND pass/fail color semantics.
   - Use a consistent, calm fill color for the progress bar to represent proportion (`0–100%`), and use an independent status pill or icon beside it when pass/fail or risk state needs to be called out.

4. **Unify warning tones and establish visual weight hierarchy:**
   - Maintain a strict visual weight hierarchy: **Critical Alert > General Warning > Core Metric > Categorical Chart**.
   - Keep general warnings (expiring soon, pending attachment, under review) on one consistent amber/ochre hue and saturation family across the entire product rather than mixing random yellows and oranges.
   - Pair status colors with non-color cues (`×` for critical/error, `!` for warning, explicit text labels) to support accessibility and rapid scanning.

## Hierarchy in operational views

Choose the first readable element from the task. A roster may need the next appointment; an exception queue may need the failed item and recovery action. Use the product’s existing spacing, type or dividers before introducing another card. A tinted header, category chip or summary strip earns its place when it helps users distinguish or compare information. Compare layouts against the task and supported viewport; a surface count or color choice alone is a preference.

## Operational space

SaaS/admin/workspace screens are not marketing landing pages. Avoid pushing the primary task below the fold with oversized headings, decorative hero regions, huge gaps, repeated descriptions, or oversized cards.

Use available horizontal space intentionally on desktop while preserving readable line lengths and clear grouping.

## Page-header restraint

高频工作台的页头文案默认只有页面名称。用字号、留白、对齐和操作位置建立层级。服务官网可保留帮助访客选择服务的介绍；用户指定的原文和正式告知按要求的位置、时机呈现。

取舍时问：**谁在当前状态下要做哪个判断？读到这句话会改变什么？** 真实但低频的背景可以省略。只在某个动作或异常状态才有用的事实，放在那个动作或状态；已有控件准确表达时，一处就够。若范围或后果会改变当前选择，在用户行动前让它可见。

以订单列表为例，按实际业务选择：

- 时间筛选已经显示「近 30 天」时，页头只写「订单」。
- 店员日常处理近期订单，页面没有时间筛选时，常态也可以只写「订单」。若搜索确实限于近 30 天，查无结果时可以说明查询范围；只有产品确有相应入口时才指引用户去查历史订单。
- 若导出确实只包含近 30 天，而用户可能理解为全量，在已有导出动作上写清范围，例如「导出近 30 天订单」。若按筛选导出，则跟随实际条件。

同样检查眉题、分区标题、卡片说明、弹窗和抽屉文案。能帮助定位不同队列的「待归还」「已归还」可以保留；在「器材借还」上方再加「工作空间」通常只增加一行阅读。控件的可访问名称、必要的字段标签和操作前的警示仍应清楚。评审时说明具体重复了哪条信息，或隐藏信息会影响哪次判断；纯粹的疏密偏好按建议处理。

## Scroll architecture & sticky boundary standard

For a desktop workspace with a long primary table, keep the filter toolbar and applied criteria available while scrolling. Keep the column headings at the top of the result area and pagination reachable at the bottom of the viewport. Size the scroll body to the remaining space; the last row must stay reachable. Open a filter near the window edge and check that both the options and Apply action fit.

Prefer one vertical scroll owner for the results. Use a discreet, discoverable scrollbar that respects platform interaction. A wide comparison table may need horizontal scrolling; a short embedded table can expand naturally. Add a finding when the arrangement causes clipping, hides an action or traps scrolling.

For narrow H5 or zoomed layouts, retain a filter entry and a concise active summary when the whole toolbar would crowd out results. Let the user edit conditions in a panel that fits the viewport. Use a distinct scroll region for an open dialog if its content needs one.

## Dashboard restraint

For each metric or chart ask:

- What decision does it support?
- What action follows?
- Does the user need it here?

A dashboard should support `Understand → Decide → Act`, not maximize chart count.

## Copy restraint

Prefer short task-oriented labels. Avoid generic AI-generated marketing copy such as “Welcome to your powerful dashboard” unless onboarding or promotion is truly part of the product.

If instructions are long, inspect whether the interface itself can become more self-explanatory.
