# 四端适配：Codex / agy / Claude Code / Muse

同一份 `SKILL.md` 四端共用（Agent Skills 格式：name + description 前置元数据）。
区别只在三件事：装到哪个目录、怎么触发、MCP 怎么配。
没有 AgentPhone 账号时四端都只能演练话术，不能真打。

## 一览

| 端 | Skill 目录（全局） | 触发 | MCP 配置 |
|---|---|---|---|
| Codex | `~/.agents/skills/wave-agent-phone`（旧版 `~/.codex/skills/`） | `$wave-agent-phone` | `~/.codex/config.toml` |
| agy（Antigravity） | `~/.gemini/antigravity/skills/wave-agent-phone`（新版 `~/.gemini/config/skills/`） | `/wave-agent-phone` | `~/.gemini/config/mcp_config.json` |
| Claude Code | `~/.claude/skills/wave-agent-phone` | `/wave-agent-phone` | `claude mcp add` 或项目 `.mcp.json` |
| Muse | `~/workspace/custom-skills/wave-agent-phone` | 直接说「电话分身」 | 走 REST 脚本，或宿主 MCP 连接器 |

一键装（自动选对目录，推荐）：

```bash
npx skills add hamjim014-droid/wave-agent-phone -g -a codex
npx skills add hamjim014-droid/wave-agent-phone -g -a antigravity
npx skills add hamjim014-droid/wave-agent-phone -g -a claude-code
```

手动装就是把本仓 clone 到上表对应目录。装完新开会话再触发。

## Codex

```bash
git clone https://github.com/hamjim014-droid/wave-agent-phone ~/.agents/skills/wave-agent-phone
codex mcp add agentphone --url https://mcp.agentphone.ai/mcp
```

`codex mcp add` 会写进 `~/.codex/config.toml`，等价手写：

```toml
[mcp_servers.agentphone]
url = "https://mcp.agentphone.ai/mcp"
```

首次使用按提示 OAuth 登录，或用 bearer：
`codex mcp add agentphone --url https://mcp.agentphone.ai/mcp --bearer-token-env-var AGENTPHONE_API_KEY`
（key 放环境变量，不写进 config.toml）。会话里 `/mcp` 查工具是否加载。
触发：`$wave-agent-phone 帮我打电话订今晚两人位，先给我看简报和费用`。

## agy（Antigravity）

```bash
git clone https://github.com/hamjim014-droid/wave-agent-phone ~/.gemini/antigravity/skills/wave-agent-phone
agy mcp add agentphone https://mcp.agentphone.ai/mcp
```

新版 agy 的 Skill 目录在 `~/.gemini/config/skills/`，不确定就用上面的
`npx skills add ... -a antigravity` 让工具选。MCP 手写配置在
`~/.gemini/config/mcp_config.json`（注意字段是 `serverUrl`，不是 `url`/`httpUrl`）：

```json
{
  "mcpServers": {
    "agentphone": {
      "serverUrl": "https://mcp.agentphone.ai/mcp"
    }
  }
}
```

改完重启，在 MCP Servers 列表或 `/mcp` 里确认工具出现，首次使用点 Authenticate 登录。
触发：`/wave-agent-phone`，或直接说「用电话分身打个电话，先演练」。
非交互/print 模式跑 agy 时记得把 Skill 目录加进可读范围（如 `--add-dir`），
否则它读不到 SKILL.md。

## Claude Code

```bash
git clone https://github.com/hamjim014-droid/wave-agent-phone ~/.claude/skills/wave-agent-phone
claude mcp add --transport http agentphone https://mcp.agentphone.ai/mcp
```

或把 MCP 写进项目根目录 `.mcp.json`（团队共享时用，不要把 key 写进去）：

```json
{
  "mcpServers": {
    "agentphone": {
      "type": "http",
      "url": "https://mcp.agentphone.ai/mcp"
    }
  }
}
```

触发：`/wave-agent-phone`。Claude Code 里拨号/发短信属于对外动作，
权限弹窗时逐项确认，不要一键全放行。

## Muse

把本目录放进 `~/workspace/custom-skills/wave-agent-phone`（含 `skill.yaml`），
新开会话直接说「电话分身」即可触发。
Muse 端默认走 REST：API key 存安全入口/环境变量 `AGENTPHONE_API_KEY`，
用 `scripts/phone_tools.py` 演练和发送；宿主若提供 MCP 连接器，
也可接 `https://mcp.agentphone.ai/mcp`，规则不变：花钱先确认、表明 AI 身份。

## 四端共同验证（装完各跑一遍）

1. 触发 Skill，让它复述铁律里「花钱先确认」一条——答不出就是没加载。
2. 跑演练：`python3 scripts/phone_tools.py check-number +14155551234` 应返回 usable。
3. 查 MCP 工具列表里有没有 agentphone 的工具；没有就先修配置，不要真拨。
4. 第一通真电话只打给用户自己的号码，确认开场表明 AI 身份、转写能拉回来。
