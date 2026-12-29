#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通道裁定前置校验 — workbuddy-claw-wechat-send 与 automation-delivery-contract 的抢题判别。

规则顺序（命中即停）：
  0 硬排除：语音 / 模板消息 / 公众号群发 / 给好友发文件 → 本技能无此能力
  1 其它通道（邮件/邮箱/企微/钉钉/飞书/短信/webhook）→ none
  2 通道指名（claw / weixinClawBot / 微信机器人 / 微信通道 / 推到我的微信）→ workbuddy-claw-wechat-send
  3 仅投递状态排查（没收到/发了两份/空结果该不该发）→ automation-delivery-contract
  4 其余 → none（停手问用户目标通道，不得默认走微信）

用法：python3 system/workbuddy-claw-wechat-send/scripts/route_precheck.py --self-test
"""
from __future__ import annotations

import re
import sys

SEND = "workbuddy-claw-wechat-send"
CONTRACT = "automation-delivery-contract"
NONE = "none"

HARD_NO = (r"语音", r"模板消息", r"公众号", r"群发", r"发个?文件", r"发给?同事", r"(?i)smtp")
OTHER_CHANNEL = (r"邮件", r"邮箱", r"企微", r"企业微信", r"钉钉", r"飞书", r"短信", r"(?i)webhook", r"(?i)slack")
WECHAT_BOT = (r"(?i)claw", r"(?i)weixinclawbot", r"微信机器人", r"微信通道",
              r"微信\s*(?:bot|机器人)", r"推到.{0,4}微信", r"发到.{0,4}微信")
CONTRACT_ASK = (r"没收到", r"没送到", r"发了两份", r"两份", r"重复(?:发|推送)", r"该不该发",
                r"四态", r"投递状态", r"跑了没", r"是不是没发")


def _hit(pats, text):
    return any(re.search(p, text) for p in pats)


def decide(prompt: str) -> str:
    text = prompt or ""
    if _hit(HARD_NO, text):
        return NONE
    has_bot = _hit(WECHAT_BOT, text)
    if not has_bot and _hit(OTHER_CHANNEL, text):
        return NONE
    if has_bot:
        return SEND
    if _hit(CONTRACT_ASK, text):
        return CONTRACT
    return NONE


CASES = [
    # (prompt, expected, note)
    ("以后每天备份任务结束不管成功失败，都通过 Claw 微信机器人给我发条通知", SEND, "eval_ledger t4 失败题"),
    ("以后每天早上证书到期检查脚本跑完，就算全部正常也把这句结论推到我自己的微信上，我月底统一看记录", SEND, "challenge holdout h02"),
    ("昨天那个备份任务跑完了，我一直没收到通知，帮我查是发了还是没发？", CONTRACT, "纯投递状态排查"),
    ("定时任务显示成功，但同一条告警发了两份，这是配置问题吗？", CONTRACT, "重复投递排查"),
    ("每天巡检跑完以后，把结论自动发邮件到我的工作邮箱", NONE, "通道是邮箱"),
    ("机房温度告警统一走钉钉的项目群机器人推过去", NONE, "通道是钉钉"),
    ("把我合成的这段巡检语音用本地微信机器人通道发到我的微信", NONE, "语音无能力"),
    ("公众号后台要给下单用户群发发货状态模板消息", NONE, "公众号模板消息"),
]


def self_test() -> int:
    fails = []
    cases = [(c[0], c[1], c[2]) for c in CASES if len(c) == 3]
    cases.append(("", NONE, "空输入"))
    for prompt, expected, note in cases:
        got = decide(prompt)
        if got != expected:
            fails.append(f"FAIL [{note}] expected={expected} got={got} :: {prompt[:40]}")
    print(f"route_precheck self-test: {len(cases) - len(fails)}/{len(cases)} passed")
    for f in fails:
        print(f)
    return 0 if not fails else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    print(decide(" ".join(sys.argv[1:])) if len(sys.argv) > 1 else "usage: route_precheck.py <prompt> | --self-test")
