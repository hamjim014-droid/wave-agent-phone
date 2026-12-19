#!/usr/bin/env python3
"""Wave 电话分身演练工具：号码校验、话术草稿、安全发送闸。

默认只演练（dry-run）：不联网、不花钱。
真发必须同时满足三件事：环境变量 AGENTPHONE_API_KEY 有值、
命令行带 --send、带 --confirm-spend。缺任何一件都拒绝发送。
"""
import argparse
import json
import os
import re
import sys
import urllib.request

API_BASE = "https://api.agentphone.ai"
E164 = re.compile(r"^\+[1-9]\d{6,14}$")
BLOCKED_PREFIXES = ("+1911", "+1N11")


def check_number(number: str) -> dict:
    ok = bool(E164.match(number))
    blocked = number.startswith(BLOCKED_PREFIXES) or number in ("911",)
    return {"number": number, "e164": ok, "blocked": blocked,
            "usable": ok and not blocked}


def draft_call(to: str, purpose: str, on_behalf: str) -> dict:
    greeting = (f"您好，我是 AI 助手，替{on_behalf}打来{purpose}，"
                "现在方便吗？")
    prompt = (
        f"你是{on_behalf}的 AI 电话助手，正在拨打电话，目的：{purpose}。"
        "开头表明 AI 身份。只谈目的范围内的事；对方要求付款、证件或验证码，"
        "或方案超出授权范围时，礼貌结束并说明会回报本人确认。"
        "对方拒绝与 AI 通话时立刻道歉挂断。"
    )
    return {"toNumber": to, "initialGreeting": greeting,
            "systemPrompt": prompt,
            "note": "演练稿：agentId 需填你账号里的 Agent ID 后才能真拨"}


def draft_message(to: str, body: str) -> dict:
    return {"to_number": to, "body": body,
            "note": "演练稿：agent_id 需填你账号里的 Agent ID 后才能真发"}


def send(path: str, payload: dict, confirm_spend: bool) -> dict:
    key = os.environ.get("AGENTPHONE_API_KEY", "")
    if not key:
        return {"sent": False, "reason": "环境变量 AGENTPHONE_API_KEY 未设置"}
    if not confirm_spend:
        return {"sent": False,
                "reason": "缺少 --confirm-spend：花钱动作必须显式确认"}
    req = urllib.request.Request(
        API_BASE + path,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json"},
        method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return {"sent": True, "status": resp.status,
                "response": json.loads(resp.read().decode() or "{}")}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check-number", help="校验 E.164 号码格式")
    c.add_argument("number")

    d = sub.add_parser("draft-call", help="生成拨打话术草稿（默认演练）")
    d.add_argument("--to", required=True)
    d.add_argument("--purpose", required=True)
    d.add_argument("--on-behalf", default="用户")
    d.add_argument("--agent-id", default="")
    d.add_argument("--send", action="store_true")
    d.add_argument("--confirm-spend", action="store_true")

    m = sub.add_parser("draft-message", help="生成短信草稿（默认演练）")
    m.add_argument("--to", required=True)
    m.add_argument("--body", required=True)
    m.add_argument("--agent-id", default="")
    m.add_argument("--send", action="store_true")
    m.add_argument("--confirm-spend", action="store_true")

    a = p.parse_args()

    if a.cmd == "check-number":
        print(json.dumps(check_number(a.number), ensure_ascii=False))
        return 0

    chk = check_number(a.to)
    if not chk["usable"]:
        print(json.dumps({"error": "号码不可用", **chk}, ensure_ascii=False))
        return 1

    if a.cmd == "draft-call":
        payload = draft_call(a.to, a.purpose, a.on_behalf)
        if a.agent_id:
            payload["agentId"] = a.agent_id
        if a.send:
            if not a.agent_id:
                print(json.dumps({"sent": False,
                                  "reason": "真拨需要 --agent-id"},
                                 ensure_ascii=False))
                return 1
            payload.pop("note", None)
            print(json.dumps(send("/v1/calls", payload, a.confirm_spend),
                             ensure_ascii=False))
        else:
            print(json.dumps({"dry_run": True, "payload": payload},
                             ensure_ascii=False))
        return 0

    if a.cmd == "draft-message":
        payload = draft_message(a.to, a.body)
        if a.agent_id:
            payload["agent_id"] = a.agent_id
        if a.send:
            if not a.agent_id:
                print(json.dumps({"sent": False,
                                  "reason": "真发需要 --agent-id"},
                                 ensure_ascii=False))
                return 1
            payload.pop("note", None)
            print(json.dumps(send("/v1/messages", payload, a.confirm_spend),
                             ensure_ascii=False))
        else:
            print(json.dumps({"dry_run": True, "payload": payload},
                             ensure_ascii=False))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
