# Wave 电话分身（wave-agent-phone）

给你的 AI 助手配一条真实电话线：打电话订位、发短信确认、接来电分诊，
每通都有记录。底层走 AgentPhone 服务，本仓是一套中文使用规范 + 演练脚本。

## 它做什么

- 拨出电话办事：订餐厅、确认预约、跟进快递，开场表明 AI 身份，事后回报转写要点
- 发短信/iMessage/WhatsApp：发之前先给你看全文
- 接来电分诊：自动接听收集信息，重要来电立刻通知你
- 查通话记录、短信会话和用量账单

## 安全设计（和原版最大的不同）

- **花钱先确认**：买号、拨号、发短信前先报费用，你点头才执行
- **表明 AI 身份**：不冒充真人，不隐瞒录音
- **只联系该联系的人**：禁止群发营销和骚扰
- **密钥不进聊天**：注册、验证码、绑卡你本人操作，key 只存环境变量
- **演练优先**：自带脚本默认 dry-run，不联网不花钱

## 安装（四端适配）

同一份 Skill，Codex / agy / Claude Code / Muse 都能装：

```bash
# Codex（触发 $wave-agent-phone）
npx skills add hamjim014-droid/wave-agent-phone -g -a codex
# agy / Antigravity（触发 /wave-agent-phone）
npx skills add hamjim014-droid/wave-agent-phone -g -a antigravity
# Claude Code（触发 /wave-agent-phone）
npx skills add hamjim014-droid/wave-agent-phone -g -a claude-code
# Muse：clone 到 ~/workspace/custom-skills/wave-agent-phone，直接说「电话分身」
git clone https://github.com/hamjim014-droid/wave-agent-phone ~/workspace/custom-skills/wave-agent-phone
```

每端的目录、MCP 配置写法和验证步骤见 `references/platforms.md`。
装完新开会话再触发。

## 开通前提

1. 你本人在 https://agentphone.ai 注册账号、绑付款方式（买号和通话收费）
2. MCP 接入（推荐）：把 `https://mcp.agentphone.ai/mcp` 加进助手的 MCP 配置，浏览器 OAuth 登录
3. 或 REST 接入：控制台生成 API key，存环境变量 `AGENTPHONE_API_KEY`

没有 AgentPhone 账号时，本 Skill 只能做话术演练，不能真打电话。

## 演练脚本（零依赖，python3 即可）

```bash
python3 scripts/phone_tools.py check-number +14155551234
python3 scripts/phone_tools.py draft-call --to +14155551234 --purpose "订今晚7点两人位"
python3 scripts/phone_tools.py draft-message --to +14155551234 --body "确认一下今晚预约"
```

真发需要同时满足：环境变量有 key、加 `--send`、加 `--confirm-spend`。缺一就只演练。

## 目录

- `SKILL.md` 流程与铁律
- `references/api-map.md` 接口速查（MCP/REST 对照）
- `references/platforms.md` Codex / agy / Claude Code / Muse 四端安装与 MCP 配置
- `templates/call-brief.md` 通话简报模板
- `scripts/phone_tools.py` 号码校验 / 话术草稿 / 安全发送闸
- `examples/` 示例简报

## 说明

独立编写，灵感来自社区公开仓库 AgentPhone-AI/skills（MIT），未复制其原文。
AgentPhone 的定价与接口以官网和文档为准。
MIT 许可，免费拿去用、改、卖，保留版权声明即可。
