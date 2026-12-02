---
name: web-cli
description: Use when executing Web UI automation, Shadow/onion-backstage testing, playwright-cli browser operations, resolving C-end H5 routes from feature names via CodeWiki, professional Web QA, third-party order UI test data preparation, resolving userId from phone/username via ops-ass/userUtil.py, seeding Shadow trial vouchers or redeem codes before querying user asset tabs, or verifying ETS/埋点 with Feishu tracking sheets (often after Redis special-scenario造数 for activity day / checkin progress).
---

# Web CLI 自动化测试总入口

本 Skill 是 `.claude/skills/web_cli/` 的总流程入口。执行 Web UI 自动化测试时，必须先读取本 Skill，再按顺序调用子 Skill。任何前置步骤未完成或验证失败，都不能继续执行后续 UI 自动化。

## 严格执行顺序

必须按以下顺序执行，不允许跳步：

1. **识别测试目标**
   - 明确用户要测试的页面、环境、业务模块、平台、账号角色、输入数据和期望结果。
   - 若需求涉及 `Shadow`、`APP运营平台`、`onion-backstage`、菜单层级或后台页面，后续必须使用 `shadow-path`。
   - **C 端 H5 且输入是功能名/页面名（没有完整 URL）时，必须先走 `codewiki-h5`**：用 CodeWiki 按功能名查前端路由，拼出 `https://7to12-*.yangcong345.com/{repo}{path}` 后再进入打开流程。禁止凭记忆或历史报告猜 path。
   - 若后续步骤需要 `userId`（H5 `getAppToken`、更新年级、写实验组、指定服务期、合格订单、研究员身份等），必须先用 `.claude/skills/web_cli/ops-ass/userUtil.py` 解析或创建，禁止在已有手机号/用户名时向用户追问 `userId`。
   - 若需求涉及 `三方订单管理 / 通用三方`、第三方订单激活、订单绑定、订单查询或平台订单同步，后续必须使用 `ops-ass` 先造数。
   - 若需求涉及创建订单或订单发货，后续必须使用 `ops-ass`，固定使用组合商品 `58932622-05ef-4f51-997c-75a86e95b5df`、金额 `598`；发货前必须先查询真实出库单号和仓库 `orderid`。
   - **造数分流（强制）**：先判定用例落在「电商平台」还是「非电商平台」。
     - **电商平台**（天猫、京东、抖店、拼多多、快手、小红书、有赞、微店、视频号小店等）：走线上 Redis token + `thirdparty_order.py` 同步。
     - **非电商平台**（通用三方「非电商平台」Tab、渠道订单、Excel 导入订单）：**禁止**使用电商造数标准；必须在测试环境 `三方订单管理 / 三方数据管理` 用上传文件造数。
   - 若需求是系统性页面巡检、缺陷发现、性能/安全/可访问性审查，后续必须使用 `dogfood`。
   - **埋点 / ETS 验收**：需求含飞书埋点表、事件名、属性字段核验时，读取 `reference/ets-tracking-verify.md`，并调用 `.claude/skills/ets-tracking-verify/`（`query_event_logs.py`）。若事件依赖「第 N 天 / 已打卡 / 活动结束」等态，**必须先**用 `ops-ass` + `ops-ass/reference/redis-special-scenario.md` 造数并 API 验收，再触发埋点。
   - **用户资产查询页缺数据**：用户信息里的体验券记录、兑换码记录，或同类「先有记录才能断言字段」的查询，当前用户没有可展示数据时，**必须先造数再查询**。按下方「查询前造数」执行，禁止把空列表当成最终结论。

2. **加载浏览器自动化能力**
   - **REQUIRED SUB-SKILL:** Use `playwright-cli`。
   - 先按 `playwright-cli` Skill 打开监控面板、准备浏览器会话和 artifact 输出目录。
   - 打开前先 `playwright-cli list`。已有会话能用时，继续用同一 `-s` 名称，不要换新 session 名再 `install-browser`。
   - 若 `playwright-cli` 不可用，先按其安装/降级方案处理；不能直接改用无证据的手工描述。

3. **解析页面路径**
   - **C 端 H5（功能名 → 路由）**：目标为 `7to12-*.yangcong345.com` 且用户未给出完整 URL 时，**REQUIRED SUB-SKILL:** Use `codewiki-h5`。先 `list_codewiki_repos` / `search_wiki` / `get_wiki_route_reference`（会话未注册则执行 `codewiki-h5/scripts/resolve_h5_routes.py`），唯一确认仓与 path，拼全量 URL（仍不含 token）。路由不唯一则停止并列出候选，禁止猜测后 `goto`。
   - **Shadow / onion-backstage**：目标页面属于 `Shadow APP运营平台`、`onion-backstage` 或测试描述出现菜单名时，**REQUIRED SUB-SKILL:** Use `shadow-path`。必须先定位 `一级菜单 / 二级菜单 / 三级菜单 / 路径`，再打开页面。页面打开后必须用 `snapshot` 或 `document.body.innerText` 验证页面内容与菜单路径一致。

4. **准备业务测试数据**
   - 条件：用例涉及三方通用订单、平台订单、创建订单、订单发货、激活课程、绑定订单或需要真实第三方订单数据。
   - **REQUIRED SUB-SKILL:** Use `ops-ass`。
   - 所有创建订单及需要发货的订单固定使用组合商品 `58932622-05ef-4f51-997c-75a86e95b5df`，订单金额必须为 `598`。
   - **电商平台**必须先完成以下前置造数，再执行 UI 测试：
     1. 从线上 Redis 获取平台 token。
     2. 同步 token 到测试环境 Redis。
     3. 从线上 `三方订单管理 / 通用三方`（电商 Tab）获取可用父订单。
     4. 调用 `thirdparty_order.py` 将订单同步到测试环境。
     5. 验证测试环境电商 Tab 能查询到同步后的订单。
   - **非电商平台**必须先完成以下前置造数，再执行 UI 测试：
     1. 打开测试环境 `三方订单管理 / 三方数据管理`（`/onion-backstage/revenue/channelManager/outerDataManager`）。
     2. 选择平台为「非电商平台的三方订单」，选择已生效渠道。
     3. 下载或按模板准备 `.xlsx`（含「支付成功订单表」；退款场景再含「退款订单表」）。
     4. 用页面「上传文件」提交，等待任务结果为成功。
     5. 到 `三方订单管理 / 通用三方` 的「非电商平台」Tab 查询刚导入的订单，确认可见后再跑用例。
   - **特殊场景 Redis（打卡天数 / 进度 / 地址写限流等）**：读取 `ops-ass/reference/redis-special-scenario.md`——先搜代码定位 key/db/prefix，再改测试 Redis；改完用业务 API 验收。埋点验收需要固定活动日或「已打卡」角标时，同样先完成此步。地址创建或更新返回「操作太频繁啦，请明天再操作，如有疑问可联系客服」时，按该文档清该用户限流缓存后再重放。
   - **查询前造数（体验券 / 兑换码，强制）**：断言对象是用户信息页签或列表字段，且当前账号没有对应记录时，先在**新页面**造数，再回到同一查询页复核。需求写明只测新页面时，不要打开旧菜单 `/shadow/#/experience-ticket`、`/shadow/#/redeem-code` 造数，也不要用旧页结果替代新页断言。细则见下方「查询前造数」。
   - **造数工具不可用 → Shadow 取数（强制兜底）**：`ops-ass` 脚本 / 接口 / Redis 特殊场景**造不出、改不了、或无法验收**所需数据时，**禁止**因此直接记失败或跳过。必须改用 `shadow-path` 打开 Shadow / onion-backstage 对应菜单，在后台页面查询或核对所需数据（用户信息、订单、退款、发货、服务期、商品、洋葱币等）；页面字段不足时，用 Shadow 登录态抓对应后台接口。取到的数据写入 `web-run-*/artifacts/`，再继续 UI / 埋点步骤。常见入口见 `shadow-path`「造数不可用时的取数兜底」。
   - **发币 / 退款门禁**：凡用例断言洋葱币到账、余额增减、退款后币不回收、退款后资格变化，适用上述 Shadow 兜底——打开 **用户管理 / 用户信息**（及退款/订单管理）做前后对照，不得仅因「H5 无法完播 / 无 App」直接记失败。
   - 若电商/非电商**标准造数链路**任一步失败：先按「Shadow 取数兜底」尝试补齐夹具；仍无法获得可断言数据时，再停止并记录失败原因与已尝试路径。

5. **执行 Web UI 自动化**
   - 使用 `playwright-cli` 打开目标测试环境页面。
   - **C 端 H5（强制）**：目标为 `7to12-*.yangcong345.com` 的 H5（福利页、活动页、resident-page、payment 我的页等，不含 `/backend/zlb`、不含 Shadow）时：
     1. 若还没有完整 URL：必须已完成第 3 步 `codewiki-h5`，使用其输出的 `rawUrl`（host + 部署前缀 + 页面 path + `userId`）。
     2. 解析 `userId` 后调用 `tokenUtil.buildH5UrlWithAppToken()`（内部 `getAppToken(userId, env)`），把 App token 拼进查询参数 `token`，再 `goto` 拼接后的 URL。禁止直接打开过期 `token=` 链接。
     - **解析 `userId`（强制）**：调用 `.claude/skills/web_cli/ops-ass/userUtil.py`。已是 `userId` 则直接用；用户给了手机号则 `phoneUserInfo`；给了用户名则 `nameUserInfo`；需要不存在则创建时用 `userCheckPhone` / `userCheckName`。URL 上已有 `userId` / `user` / `sojumpparm` 且为合法 id 时可直接用。解析失败不得跳过 H5 打开。
   - 每次关键操作后用 `snapshot`、页面文本、网络请求或 DOM 查询确认状态。
   - **需求规则必须全覆盖**：执行前对照需求/用例中的规则清单（RT/AS/BR、状态口径、展示口径）。每一条都必须给出通过或失败结论。
     - 能执行则按真实结果判定。
     - **覆盖不到一律记失败**，不得记阻塞、跳过、未执行或 Out of Scope。包括：缺造数、缺账号、缺 App 会话、缺飞书私聊、缺未上架商品、规则无对应用例、夹具未覆盖规则子项（如只测实付未测退款金额）。
     - 失败记录必须写：规则 ID、未覆盖原因、期望、实际（未执行/无法造数等）、证据（缺夹具、缺入口截图或规则原文）。
     - 仅当整次运行无法登录目标环境、无法打开任何页面时，才允许将**整轮**标为阻塞；已打开页面后漏掉的单条规则仍记失败。
   - **截图证据必须精确命中断言对象**：
     1. 截图前先将目标字段、提示、表格行或弹窗滚动到可视区，并确认目标文本实际可见。
     2. 优先截取包含目标对象及必要上下文的元素区域；使用整页截图时，目标证据也必须出现在当前画面内。
     3. 对“字段缺失 / 按钮缺失”类负向结论，截图必须完整展示该字段按设计应出现的区块，不能截页面上半部分后凭页面文本推断。
     4. 截图落盘后必须重新读取图片核对；若图片中看不到报告声称的证据，立即重截，禁止将其写入证据索引。
     5. DOM 文本、Network、Trace 可作为辅助证据，但不能替代用户明确要求的可视截图证据。
   - 对涉及菜单的页面，报告中必须记录实际使用的菜单路径。
   - 对涉及三方订单的页面，报告中必须记录本次使用的 `platform`、`orderId`、`ycSkuId` 和必要的额外参数。
   - 非电商场景额外记录：`channel`（渠道名称/ID）、上传任务 ID、Excel 文件名、支付订单号。
   - **UI 分支 / 接口迁移场景（强制）**：若弹窗或表单存在互斥选项（如「停用全部 / 停用部分」、创建/追加多种类型），且需求或用例指定了某一分支对应的新接口，则：
     1. 先读取弹窗当前默认选中项，不得默认沿用。
     2. 显式切换到用例/需求要求的分支后再提交。
     3. 用 `playwright-cli network` 断言该分支的期望 URL；禁止用另一分支的请求结果替代判定。
     4. 报告中必须写明：所选分支、默认项是否被覆盖、实际命中 URL、期望 URL。
   - **组合商品上架进入待审核（强制）**：上架后出现「已提交审批，审批通过后才可上架」，或商品仍是待上架、审核单是待审核时，不得把 `PUT /api/v3/skuGood/shelve` 返回 200 当成上架完成。必须继续走审核：
     1. 留在 `商品中心 / 组合商品管理`（`/shadow/#/shadow-admin/sku-group-good-manage`），打开页签「商品审核」。
     2. 只处理本次商品。行内按钮文案是「去审批」。页面没有「去审核」三个字时，点「去审批」，不要停。
     3. 进入审核页后核对状态为待审核，再点「审批通过」。用例写明拒绝时才点「审批拒绝」。
     4. 通过标准：`PUT /api/good/good/skuGood/review/set` 为 HTTP 2xx；该审核行变为「通过」；选择立即上架时，全部商品列表中的状态变为「已上架」。
     5. 只打开「查看详情」，或只调用 `review/info`、`get/review`，都不算审完。

6. **系统性 QA 或证据采集**
   - 条件：用户要求“全面测试”“页面巡检”“质量检查”“缺陷报告”“性能/安全/可访问性检查”等。
   - **REQUIRED SUB-SKILL:** Use `dogfood`。
   - 按 `dogfood` 的 6 阶段流程采集截图、trace、video、console、network 和最终报告。
   - 若只是执行明确的单条用例，可不启用 `dogfood`，但仍必须保留关键证据。

6b. **埋点 / ETS 字段验收**（与 UI 可并行，但造数在前）
   - 条件：用户给出飞书埋点表/需求埋点节，或 case 含埋点 TC。
   - 必读：`reference/ets-tracking-verify.md`；脚本：`.claude/skills/ets-tracking-verify/scripts/query_event_logs.py`。
   - 每个属性一行结论：`pass` / `attr_mismatch` / `validate_failed` / `not_triggered` / `meta_missing` / `客户端对齐 / ETS 无法验收`。
   - 优先 App 真机触发；H5 console `browserDataTrack` 只证明桥接，不能单独当 ETS 通过。
   - 产物：`web-run-*/artifacts/ets-*.json` + 字段表报告。

7. **生成 UI 自动化测试报告**
   - **REQUIRED SUB-SKILL:** Use `genr-report`。
   - 只要第 5 步已经执行 Web UI 自动化，就必须调用 `genr-report`，不能跳过。
   - 必须基于真实执行结果、截图、trace、video、console、network 和前置造数记录生成报告。
   - 若只是调试浏览器连通性、且没有执行任何自动化测试步骤，可不调用 `genr-report`，但最终回复必须说明“未执行 UI 自动化，未生成报告”。
   - 若使用 MCP Chart Server 失败，报告必须说明降级原因，不能伪造图表。

8. **输出测试结果**
   - 先给结论：通过、失败、阻塞或未执行。
   - 若失败，说明失败步骤、实际现象、期望结果、证据路径和下一步建议。
   - 需求规则未覆盖或无法执行：按**失败**输出，不要写成阻塞。
   - 仅整轮无法进入测试环境时，才说明阻塞点；不要伪造通过。

## 解析 userId（强制）

任何需要 `userId` 的步骤（H5 `getAppToken`、更新年级、写 AB 组、指定服务期、合格订单、研究员身份、历史大会员等）必须调用 `.claude/skills/web_cli/ops-ass/userUtil.py`，不要手写 id。

| 用户给出的值 | 调用 | 说明 |
| --- | --- | --- |
| 已是 `userId`（Mongo ObjectId 形态） | 直接使用；可选 `userInfo(userId)` 核对 | 不要再注册 |
| 11 位手机号 | `phoneUserInfo(phone)` | 只查不建；`userId` 为空表示不存在 |
| 用户名 / 洋葱 ID | `nameUserInfo(name)` | 只查不建 |
| 手机号且允许新建测试账号 | `userCheckPhone(phone)` | 存在则返回，不存在则 `creatUserPhone` |
| 用户名且允许新建测试账号 | `userCheckName(name)` | 存在则返回，不存在则 `creatUserName` |

加载示例：

```python
from pathlib import Path
import importlib.util

module_path = Path(".claude/skills/web_cli/ops-ass/userUtil.py").resolve()
spec = importlib.util.spec_from_file_location("userUtil", module_path)
user_util = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(user_util)

# 已有手机号：只查
info = user_util.phoneUserInfo("18101061453")
user_id = info.get("userId") or ""
# 需要夹具且允许创建：user_util.userCheckPhone("18101061453")
```

- 用例要求**已有账号**（如已绑手机兑换）时只用查询接口，禁止 `userCheck*` 误创建。
- `userInfo` 返回空对象，不代表 Shadow 搜不到该用户。用例已指定 `userId` 时继续用该 id，禁止 `userCheck*` 换号。
- 用例要求**新账号**时才用 `userCheckPhone` / `userCheckName` / `creatUserPhone` / `creatUserName`。
- `userId` 解析失败：该条用例记失败，写明入参类型和 `msg`；不要改用其他账号顶替，除非用户明确允许。
- 报告可写 `userId`；手机号脱敏；不要把 usercore 内网地址当对外证据。

## 查询前造数（体验券 / 兑换码）

用户信息、列表、详情要断言「已有记录」的字段时，先确认当前用户是否已有数据。没有则先造数，再回到原查询页复核。造数成功但页面仍空白时，先对 Network 响应体和表格单元格，不要重复造数。

环境固定 Shadow 测试站。登录用 `tokenUtil.getShowTokenStorageState(env="test")`，storage state 放仓库内，会话结束删除。不要打印 token。

| 要查的页 | 没有数据时先做 | 造完再查 |
| --- | --- | --- |
| 用户信息 → 体验券记录 | 体验券管理(新) 手动发放 | 同一 `userId` 打开体验券记录 |
| 用户信息 → 兑换码记录 | 兑换码管理(新) 生成批次；用户无法核销时改查已核销用户 | 已核销用户的兑换码记录 |
| 其它「空列表无法断言字段」的查询 | 对应新页面写入一条最小数据 | 原查询条件再查一次 |

新菜单（需求写「新」时只用这些，旧菜单不计入）：

| 页面 | 路径 |
| --- | --- |
| 体验券管理(新) 列表 | `/shadow/#/shadow-admin/experience-ticket/batch` |
| 体验券管理(新) 手动发放 | `/shadow/#/shadow-admin/experience-ticket/batchCreate` |
| 兑换码管理(新) | `/shadow/#/shadow-admin/redeem-code` |
| 兑换码审批(新) | `/shadow/#/shadow-admin/redeem-code-list` |
| 用户信息 | `/shadow/#/shadow-admin/user-management` |

### 体验券：先发放，再查用户记录

1. 沿用用例指定的 `userId`。把该 id 写成仅一列的 CSV，上传前确认文件在仓库内。
2. 打开手动发放。最小可用组合：名称 10 字以内、规则「专用型」、课程 id `afdcca5f-f86e-11ed-9740-56a786333721`、适用范围 13 字以内、有效期 `7`、数量 `1`、描述必填、上传上述 CSV。
3. 等到页面出现 CSV 文件名（OSS 上传完成）再点「生成体验券」并确认。未上传完就提交会停在「请上传或输入用户id」。
4. 通过标准：`POST /api/virtual/trial/trial-voucher/shadow/trialVouchers/addByManual` 为 HTTP 2xx，且手动列表能按名称回查到该行。响应体为空对象 `{}` 仍可算创建成功，以 2xx 加列表回查为准。
5. 回到用户信息，用同一 `userId` 打开「体验券记录」。

查询时同时看接口和表格：

- 新列表接口 `GET /api/virtual/trial/trial-voucher/shadow/trialVouchers/list` 的 body 是 `{ "list": [ ... ] }`。
- 旧接口 `GET /api/user/trialVouchers/list` 的 body 是 JSON 数组。单条字段（含 `content.name` / `kind` / `rangeDescription`）可与新接口一致。
- 页面 `experienceTab` 写的是 `const list = res.data ?? []`，再按 `row[0].content.name` 展示。`res.data` 若是 `{ list: [...] }` 而不是数组，表格会只剩 1 行且名称、类别、适用范围为空，发放数量为 1。这时接口里已有 `content.name`，记展示缺陷，不要当成发放失败再造一次。

### 兑换码：先生成；核销不了就查已有用户

用户页「兑换码记录」只展示已核销记录。待审批批次、未核销的码不会出现在该页签。

1. 在兑换码管理(新) 生成最小批次。时长用表单项「时长：」下的 `input[type=number]`，不要点到文案里带「时长」的学科学段只读框。到期日打开日期面板点选日期，文本填充不会绑定，会报「请选择兑换码到期时间」。
2. 通过标准：`POST /api/virtual/admin/redeem-code/shadow/redeemCodeBatch/shadowCreate` 为 HTTP 2xx，审批列表能看到该批次。
3. 批次为「待审批」，或勾了校验手机而当前用户没有手机号时，不要继续对这个用户断言兑换码记录。短信核销完不成，`byUser` 会一直是空数组。
4. 改为只读查库，找已经核销过的 `user_id`，再用该用户打开兑换码记录。服务名 `redeem-code`，表 `redeem_code`（不要查 `phone` / `ph`）。

```bash
SCRIPT_DIR=".claude/skills/api-test-suite/scripts"
python3 "$SCRIPT_DIR/fetch_gitlab_db_config.py" \
  --service-name redeem-code \
  --output "<run_dir>/db-config.json" \
  --redact
python3 "$SCRIPT_DIR/db_readonly.py" --config "<run_dir>/db-config.json" query \
  --sql "SELECT user_id, batch_id, status, redeem_time FROM redeem_code WHERE user_id IS NOT NULL AND user_id <> '' AND redeem_time IS NOT NULL ORDER BY redeem_time DESC LIMIT 8"
```

只读。禁止 INSERT / UPDATE / DELETE。stdout 和报告只保留 `user_id`、批次、状态、核销时间，不写连接串、密码、兑换码全文、手机号。

## 子 Skill 调用规则

| 子 Skill | 触发条件 | 必须发生在 |
| --- | --- | --- |
| `playwright-cli` | 所有 Web UI 自动化、页面操作、截图、表单填写、网络/console 检查；C 端 H5 须先 `buildH5UrlWithAppToken` 再打开 | 第 2 步开始 |
| `codewiki-h5` | C 端 H5 测试且输入是功能名/页面名、缺少完整 7to12 URL | 打开 H5 前（第 3 步） |
| `shadow-path` | Shadow、APP运营平台、`onion-backstage`、菜单层级；**造数工具不可用时的后台取数兜底** | 打开后台页面前；造数失败后补数时 |
| `ops-ass` / `userUtil.py` | 任意步骤需要 `userId`：仅有手机号或用户名、H5 拼 token、更新年级、实验组、服务期、合格订单 | 调用 `getAppToken` 或造数接口之前 |
| `ops-ass` | 三方通用订单、平台订单、激活课程、订单绑定、订单查询、第三方订单同步；**电商用 Redis 同步，非电商用三方数据管理上传**；特殊场景 Redis 补数（打卡天数等，见 `ops-ass/reference/redis-special-scenario.md`） | UI / 埋点触发前 |
| `ops-ass` 发货流程 | 创建订单、发货、出库、仓库回调、物流信息 | 创建订单及发货操作前 |
| `ets-tracking-verify`（+ `reference/ets-tracking-verify.md`） | 飞书埋点表、ETS 实时日志、事件属性字段验收；依赖活动态时先 Redis 造数 | 造数与触发之后、出字段结论时 |
| `dogfood` | 系统性 QA、页面巡检、缺陷发现、性能/安全/可访问性检查、正式测试报告 | 页面可访问且前置数据准备完成后 |
| `genr-report` | UI 自动化报告、可视化报告、测试交付报告、图表化测试结果 | Web UI 自动化执行后、最终输出前 |

## 禁止事项

- 禁止未完成 `ops-ass` 造数就执行三方订单 UI 自动化（标准链路失败时须先走 `shadow-path` 取数兜底，仍无数据再记失败）。
- 禁止在造数脚本/Redis 不可用时直接跳过断言或记阻塞，而不先用 `shadow-path` 打开 Shadow 后台查询所需数据。
- 禁止对「通用三方 / 非电商平台」用例使用电商造数标准（Archery Redis token、`thirdparty_order.py`、线上电商父订单同步）。
- 禁止在电商 Tab 造数后用其结果断言非电商 Tab。
- 禁止未使用 `shadow-path` 就猜测 `onion-backstage` 菜单路由。
- 禁止 C 端 H5 在用户只给功能名时跳过 `codewiki-h5`、凭记忆或历史报告猜 path；禁止用后端 API path 冒充 H5 页面 path。
- 禁止只凭页面打不开就判定功能失败；必须先确认登录态、环境、菜单路径和网络请求。
- 禁止打开 C 端 H5 时跳过 `getAppToken` / `buildH5UrlWithAppToken`，或沿用用户粘贴链接里的过期 `token`。
- 禁止在已有手机号或用户名时向用户追问 `userId`；必须用 `ops-ass/userUtil.py` 的 `phoneUserInfo` / `nameUserInfo`（需要创建时用 `userCheckPhone` / `userCheckName`）获取。
- 禁止手写猜测 `userId`，或用 Shadow 登录账号冒充 C 端 `userId`。
- 禁止在终端、报告或 Skill 中输出明文密码、token、Cookie、Authorization。
- 禁止把线上数据写入测试环境前不做验证。
- 禁止测试失败时只给“失败”结论，必须给出证据和可复现步骤。
- 禁止将需求已写明但未执行/无法执行的规则记为阻塞、跳过或未覆盖；必须记失败。
- 禁止引用未显示断言对象的截图；截图与结论不一致时必须重截或将该结论标记为“缺少截图证据”。
- 禁止用页面完整文本抓取结果冒充截图证据；文本证据与图片证据必须在报告中区分标注。
- 禁止执行了 Web UI 自动化后不调用 `genr-report`。
- 禁止未执行测试或缺少证据时调用 `genr-report` 生成通过报告。
- 禁止在「接口替换 / 路由迁移」类用例中，沿用弹窗默认选项却断言另一分支接口；例如默认「停用全部」时不得据此判定「停用部分 / partStop」是否已切换。
- 禁止组合商品上架出现「已提交审批」后停在待审核。必须打开「商品审核」并点击「去审批」，再点「审批通过」或用例要求的「审批拒绝」。
- 禁止已有会话能用时，换新 session 名再 `install-browser`。Playwright 不用系统 Chrome.app；本机 `~/Library/Caches/ms-playwright` 已有对应 Chromium 时不得因换 session 或沙箱空缓存重复下载。
- 禁止查询页当前无体验券/兑换码等记录时，不造数直接以空列表作为最终结论。
- 禁止为补体验券或兑换码记录调用 `userCheck*` 替换用例已指定的用户。
- 禁止需求指定新页面时，用旧版体验券管理 / 兑换码管理的请求结果代替新页断言。
- 禁止在报告、日志、Skill 中输出数据库 URI、密码、手机号；`db-config.json` 不得提交。
- 禁止埋点验收时未重拉最新飞书埋点表、仍用旧字段清单；禁止未 Redis/API 验收活动态就断言依赖「第 N 天/已打卡」的埋点属性。
- 禁止把 ETS `meta_missing` 写成客户端未上报；禁止把错误 `scene`/`pageName` 的同名事件当通过；禁止仅凭 H5 console bridge 判定 ETS 通过。

## UI 分支 → Network 断言（接口迁移专用）

当需求形如「旧接口 A → 新接口 B」，且页面同一入口下有多个模式时，按分支建映射表再执行：

| UI 分支 | 期望 Network | 不得用其替代判定的结果 |
|---|---|---|
| 停用部分 | `.../redeemCodebatch/partStop`（或需求写明的新路径） | 停用全部打到的旧批次接口 |
| 停用全部 | 需求单独给出的全部停用接口；未给出则单独记录，不冒充 partStop | 停用部分的 partStop |
| 查询 / 追加 / 创建 | 需求对应新路径 | 同页其它 tab 的请求 |

执行清单：

```text
1. snapshot 确认弹窗选项与默认选中项
2. 显式 click/选择目标分支（即使看起来已选中也要复核 aria-checked / class）
3. 完成该分支必填（如停用部分需勾选具体兑换码）
4. 提交后立即 playwright-cli network，过滤旧路径关键字与新路径关键字
5. 仅当目标分支的期望 URL 出现，才判定「接口已替换」通过
```

## 页面写操作成功判定（创建 / 追加 / 停用强制）

接口迁移场景下，**「路由已切换」≠「页面功能可用」**。对配置页创建、追加、停用等写操作，必须同时满足：

| 层级 | 通过条件 | 不通过示例 |
|---|---|---|
| 路由 | Network 命中需求新路径 | 仍打旧 `/api/virtual/...` |
| 契约 | 请求 Method 正确；Response **HTTP 2xx**；业务成功字段存在（如创建返回 `id`） | 打到新路径但 **500**；页面提示「服务似乎在开小差」 |
| 页面 | 无通用失败 toast；有成功反馈或可回查到新数据 | 仅看到路由对了就判 passed |
| 证据 | 保存 Request Payload + Response Body（可脱敏）+ 页面截图 | 只有截图、没有响应体 |

强制规则：

1. **页面创建/追加/停用用例**：以「该页真实表单提交成功」为 P0 通过标准；`status!=2xx` 一律 failed，不得因「已切新路由」判 passed。
2. **出现通用失败文案**（如「服务似乎在开小差」）时：必须展开失败请求的 Response `message`/`code` 写入报告；禁止只记 toast。
3. **关键表单分支至少各跑一条成功路径**（例：创建链接=是/否；一码一用/一码多用；不同申请用途）。只跑造数用的单一组合不算页面创建已覆盖。
4. **纯接口用例（ITC-xxx 接口测试）不得替代页面创建结论**：
   - API 用例可用手写合法 body 验证注入/转换逻辑；
   - 页面用例必须用前端实际组包；二者 payload 不一致时，以页面失败为准记缺陷，并反哺 API 增加「前端组包」回归。
5. **推荐执行顺序**：先 UI 打通一条创建成功并固化 Request Payload 为 golden fixture → 再用该 fixture 跑 API 专项（createdBy 等），避免 API 假绿、页面 500。

```text
页面创建最小通过清单：
1. 按用例填完必填（含目标分支选项）
2. 点击生成/提交
3. network：新路径 + status 2xx + response 含批次 id（或约定成功字段）
4. 页面无失败 toast；可选：查询页/审批页回查到新批次
5. 落盘：request.json + response.json + 结果截图
任一环节失败 → 该创建用例 failed，不得降级为「路由通过」
```

## 最小执行模板

当用户要求执行 Web UI 自动化时，按这个模板行动：

```text
1. 读取 web-cli 总入口。
2. 读取并遵循 playwright-cli。
3. 若是 C 端 H5 且只有功能名，读取并遵循 codewiki-h5：查路由并拼全量 URL。
4. 若是 Shadow/onion-backstage 页面，读取并遵循 shadow-path。
5. 若是三方订单场景，读取并遵循 ops-ass：先判断电商 / 非电商，再按对应造数路径完成前置数据。
5b. 若需活动态/打卡进度：ops-ass + redis-special-scenario.md（先搜代码再改 Redis，API 验收）。
5c. 造数工具造不出所需数据：shadow-path 打开对应后台菜单取数/核对，再继续。
5c2. 用户信息等查询页缺体验券/兑换码记录：按「查询前造数」先造再查；兑换核销无法完成时只读库找已有用户再查。
5d. 若是埋点/ETS 验收：reference/ets-tracking-verify.md + ets-tracking-verify 脚本；每个字段一行结论。
6. 打开测试环境页面并执行 UI 自动化步骤；C 端 H5 先用 `userUtil` 解析 `userId`，再 `buildH5UrlWithAppToken` 后打开。组合商品上架若提示已提交审批，继续走「商品审核」的「去审批」，直到审核通过且立即上架的商品变为已上架。
7. 若用户要求全面 QA，读取并遵循 dogfood 采集完整证据。
8. 自动化执行后，必须读取并遵循 genr-report 生成图表化 UI 自动化测试报告。
9. 输出测试结论、关键证据和阻塞/缺陷信息。
```
