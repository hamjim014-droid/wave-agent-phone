# AgentPhone 接口速查

基址：REST `https://api.agentphone.ai`，MCP `https://mcp.agentphone.ai/mcp`。
REST 除注册外都要 `Authorization: Bearer <AGENTPHONE_API_KEY>`。
完整参数以官方文档 https://docs.agentphone.ai 为准，下表只记常用入口和计费提醒。

## 资源层级

账号 → Agent（电话人格）→ 号码 → 通话/短信；Webhook 可挂账号级或 Agent 级。

## 常用入口

| 事情 | REST | 备注 |
|---|---|---|
| 买号码 | `POST /v1/numbers` | 计费，买前确认价格 |
| 列号码 | `GET /v1/numbers` | |
| 查号码类型 | `GET /v1/numbers/lookup` | 按次计费 |
| 释放号码 | `DELETE /v1/numbers/{id}` | 不可恢复，先确认 |
| 发消息 | `POST /v1/messages` | SMS/iMessage/WhatsApp 同一入口，响应 channel 说明实际渠道 |
| 消息反应 | `POST /v1/messages/{id}/reactions` | iMessage/WhatsApp 才支持 |
| 列会话 | `GET /v1/conversations` | |
| 拨电话 | `POST /v1/calls` | 带 systemPrompt 时 AI 自主对话；计费，需绑付款方式 |
| 查通话/转写 | `GET /v1/calls/{id}`、`/transcript` | |
| 挂断 | `POST /v1/calls/{id}/end` | |
| 建/改 Agent | `POST /v1/agents`、`PATCH /v1/agents/{id}` | 声音、提示、入站模式 |
| 绑号码到 Agent | `POST /v1/agents/{id}/numbers` | |
| 联系人 | `/v1/contacts` | |
| 用量 | `GET /v1/usage`（及 daily/monthly/by-number/by-agent） | 每周核对 |
| 电话验证码 | `/v1/verify/send`、`/v1/verify/check` | 计费；只用于自己产品验证用户 |
| Webhook | `/v1/webhooks`、`/v1/agents/{id}/webhook` | 入站事件推送，验签 |

## MCP 方式

把 `https://mcp.agentphone.ai/mcp` 加为 Streamable HTTP MCP 服务器，
首次使用浏览器 OAuth 登录。工具覆盖账号、号码、消息、会话、联系人、
通话、Agent、Webhook；发消息后可用 watch 类工具等回复，不必轮询。
具体工具名以服务器当次列出的为准，不要凭记忆编。

## 坑

- 入站 `webhook` 模式没配 webhook 时来电直接失败；不确定就用 `hosted`。
- 拨出电话要求账号已绑付款方式，新账号可能要先充值。
- 不能拨紧急号码；释放号码无退款且找不回。
- 号码一律 E.164：`+` + 国家码 + 号码。
