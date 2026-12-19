---
name: wave-agent-phone
description: >-
  Wave 电话分身：给 AI 助手配一个真实电话号码（美国/加拿大），
  通过 AgentPhone 的 MCP 或 REST 接口打电话、发短信、接来电、看通话记录。
  当用户说给助手弄个手机号、打电话订位、发短信确认、接电话分诊、
  电话分身、agent phone 时触发。
  不用于群发营销、骚扰、冒充真人、绕过平台验证，或未经同意联系陌生人。
---

# Wave 电话分身

让助手有一条自己的电话线：能拨出去办事，能接进来分诊，
每通电话和每条短信都有记录可查。号码和通话走 AgentPhone 服务，
本 Skill 只规定怎么安全地用它。

## 铁律

1. **花钱先确认。** 买号码、拨出电话、发短信、查号码信息都可能计费。
   动手前把预计费用和对象报给用户，用户点头才执行；没点头只做演练（dry-run）。
2. **表明 AI 身份。** 拨出电话开头就说清：这是 AI 助手，替谁打、为什么打。
   不冒充真人，不模仿具体个人的声音，不隐瞒录音/转写。
3. **只联系有理由联系的人。** 对方是用户要订位的商家、约好的联系人、
   或明确同意接收消息的人。禁止群发、营销轰炸、反复拨打无人接听的号码。
4. **账号和密钥归用户。** 注册、邮箱验证码、绑付款方式由用户本人在官网完成；
   API key 只存环境变量或密钥管理器，绝不写进聊天、代码或仓库。
5. **紧急情况不用它。** 不能拨 911/N11/危机热线；遇到紧急情况让用户本人直接拨打。
6. **记录要回报。** 每通电话结束后把结果、关键答复、待办告诉用户，
   附通话记录 ID；没打通就说没打通，不编对话。

## 开通（一次性，用户本人操作）

1. 用户在 https://agentphone.ai 注册账号，自己收邮箱验证码、绑付款方式。
2. 二选一接入：
   - **MCP（推荐）**：把托管 MCP 地址 `https://mcp.agentphone.ai/mcp`
     加进助手的 MCP 配置，首次使用浏览器 OAuth 登录，不用贴 key。
   - **REST**：在控制台生成 API key，存进环境变量 `AGENTPHONE_API_KEY`，
     接口基址 `https://api.agentphone.ai`，请求头 `Authorization: Bearer <key>`。
3. 买一个美国/加拿大号码并绑定到一个 Agent（电话人格：名字、声音、开场白、系统提示）。
   买号前先报价格和月费，用户确认再买。号码释放后找不回来，释放前必须再确认。

## 日常用法

### 拨出电话办事（订位、确认、跟进）

1. 先写通话简报：打给谁、目的、必须问清的 3 件事、能接受的备选方案、
   什么情况立刻挂断回来问用户。模板见 `templates/call-brief.md`。
2. 把简报和预计费用给用户看，确认后再拨。
3. 开场白固定结构：表明 AI 身份 → 替谁打 → 一句话目的 → 对方是否方便。
4. 通话中只谈简报范围内的事；对方要求付款、提供证件/验证码、改约超出授权范围，
   礼貌结束并回报用户，不当场答应。
5. 结束后拉取转写，提炼结论回报：订成了没、时间、确认号、对方原话要点。

### 发短信 / 消息

- 号码一律 E.164 格式（`+1` 开头等）。发之前把全文给用户看。
- 一条只说一件事；对方回复后先汇报再决定回不回，不自作主张连续聊。
- iMessage/WhatsApp 的反应、按钮等高级功能对方不支持时会报错，降级为纯文本。

### 接来电分诊

- 入站模式二选一：`hosted`（平台按系统提示自动接听，事后给转写）或
  `webhook`（每轮对话转发到自己的服务器，可查资料再答）。
- 没配 webhook 就别用 webhook 模式，来电会直接失败；上线前先拨一通自测。
- 系统提示里写清：表明 AI 身份、只收集信息不承诺、骚扰/推销礼貌结束、
  重要来电记录姓名和回拨号码并立刻通知用户。

### 查记录和用量

- 通话、短信、会话、联系人、用量都有查询接口，见 `references/api-map.md`。
- 每周看一次用量和账单，异常拨打/短信量立刻停用并告诉用户。

## 演练优先

真拨之前先用自带脚本演练，确认号码格式和话术没问题：

```bash
python3 scripts/phone_tools.py check-number +14155551234
python3 scripts/phone_tools.py draft-call --to +14155551234 --purpose "订今晚7点两人位"
python3 scripts/phone_tools.py draft-message --to +14155551234 --body "您好，确认一下今晚的预约"
```

脚本默认不联网、不花钱；只有加 `--send` 且环境变量里有 key、
并显式带上 `--confirm-spend` 时才会真发。

## 边界与合规

- 遵守当地电话/短信法规（如美国 TCPA）：营销类联系需要事先书面同意，
  对方说停就停，并记入不再联系名单。
- 录音前注意双方同意州的法律；不确定就关录音、只留转写，或开场先告知。
- 不用这个号码注册第三方账号收验证码，不替用户过平台风控。
- 密钥疑似泄露：立刻让用户在控制台轮换，并检查近期用量。

## 四端适配

本 Skill 适配 Codex、agy（Antigravity）、Claude Code、Muse，
同一份 SKILL.md 共用，区别只在安装目录、触发方式和 MCP 配置写法，
详见 `references/platforms.md`。要点：

- Codex：装 `~/.agents/skills/`，`$wave-agent-phone` 触发，
  MCP 写 `~/.codex/config.toml` 的 `[mcp_servers.agentphone]`。
- agy：装 `~/.gemini/antigravity/skills/`（新版 `~/.gemini/config/skills/`），
  `/wave-agent-phone` 触发，MCP 写 `~/.gemini/config/mcp_config.json`，
  远程地址字段是 `serverUrl`。
- Claude Code：装 `~/.claude/skills/`，`/wave-agent-phone` 触发，
  `claude mcp add --transport http agentphone https://mcp.agentphone.ai/mcp`。
- Muse：放 `~/workspace/custom-skills/`，直接说「电话分身」，
  默认走 REST 脚本，key 存安全入口/环境变量。

无论哪一端，铁律不变；宿主读不到本文件或 MCP 工具没加载时，
先修配置并如实说明，不要假装能打电话。

## 说明

本 Skill 为独立编写的使用规范，灵感来自社区公开的 AgentPhone 技能仓库
（https://github.com/AgentPhone-AI/skills ，MIT）。
AgentPhone 服务本身的定价、可用地区和接口以官网 https://agentphone.ai
与文档 https://docs.agentphone.ai 为准，使用前请核对最新说明。
