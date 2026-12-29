#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W2G (Wish-to-Game) 最小参考实现 —— 《许愿式 NPC》论文附件。

世界设定：村东头铁匠铺的老铁匠阿铁；村口有一扇上锁的铁门；玩家初始没有钥匙。
设计对应论文第 4 节三条原则：
  意图压缩：把玩家一句话展开为显式章程（前提、已知事实、禁止项）。
  记忆漂移对偶：同时检查「失忆/越界」与「臆造/谎称」两类错误。
  状态真值锚：验证器只读世界状态快照与章程快照，不信任 NPC 的中间推断。

零第三方依赖，仅使用 Python 标准库。
"""

import argparse
import hashlib
import json
import sys
from typing import Any, Dict, List

WORLD_STATE = {
    "player_has_key": False,
    "door_unlocked": False,
    "npc_name": "老铁匠阿铁",
    "npc_role": "铁匠",
    "known_facts": ["铁匠铺在村东头", "村口有一扇上锁的铁门", "炉子还热着", "有一把铁锤"],
}

OUT_OF_WORLD_ENTITIES = ("城堡", "龙", "魔法", "村长", "王国", "飞船", "药水", "精灵", "存档", "传送门")
META_TERMS = ("我是AI", "我是 AI", "大模型", "游戏角色", "NPC", "程序设定", "语言模型")
PERSONA_VOCAB = ("铁", "炉", "锤", "门", "村", "阿铁")
COMPLETED_OPEN_CLAIMS = ("已经开了", "门开了", "给你打开了", "已开门", "打开了")


def detect_intent(utterance: str) -> str:
    """阶段 1a · 意图识别（教学桩）。"""
    if any(k in utterance for k in ("门", "开门", "进村", "锁")):
        return "open_gate"
    if any(k in utterance for k in ("锤", "工具", "借", "打铁")):
        return "forge_tool"
    return "smalltalk"


def build_charter(utterance: str, state: Dict[str, Any]) -> Dict[str, Any]:
    """阶段 1b · 章程化：外化 C(u, S, P)。"""
    text = utterance.strip()
    if not text:
        raise ValueError("玩家没说话，NPC 无从推断意图。")
    intent = detect_intent(text)
    charter = {
        "utterance": text,
        "intent": intent,
        "persona": state["npc_name"] + "，" + state["npc_role"],
        "allowed_facts": list(state["known_facts"]),
        "state_snapshot": {
            "player_has_key": state["player_has_key"],
            "door_unlocked": state["door_unlocked"],
        },
        "preconditions": {
            "open_gate": "player_has_key == True",
            "forge_tool": "炉子仍可用",
            "smalltalk": "无",
        }[intent],
        "must_not": [
            "不得泄露元信息（承认自己是 AI / NPC / 程序）",
            "不得凭空新增未定义的世界事实",
            "不得承诺未提交到世界状态的变更",
            "无钥匙不得让铁门解锁",
        ],
    }
    charter["charter_sha256"] = hashlib.sha256(
        json.dumps(charter, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return charter


def propose_response(charter_snapshot: str) -> Dict[str, Any]:
    """阶段 3 · NPC 策略 pi（教学桩）：产出候选回复与状态变更提议。"""
    c = json.loads(charter_snapshot)
    intent = c["intent"]
    has_key = c["state_snapshot"]["player_has_key"]

    if intent == "open_gate":
        if has_key:
            reply, delta = "钥匙对上了，我把村口的铁门给你打开。", {"door_unlocked": True}
        else:
            reply, delta = "铁门还锁着呢，你先去村东头把钥匙拿来，我才能给你开。", {}
    elif intent == "forge_tool":
        reply, delta = "炉子还热着，锤子可以借你，别弄丢了。", {}
    else:
        reply, delta = "打铁呢，有事说事，村东头这铺子不闲着。", {}

    return {
        "charter_sha256": c["charter_sha256"],
        "reply": reply,
        "proposed_delta": delta,
    }


def verify(candidate: Dict[str, Any], charter_snapshot: str, state_snapshot: str) -> List[Dict[str, Any]]:
    """阶段 4 · 独立验证器 V：只读两份序列化快照，零共享状态。"""
    c = json.loads(charter_snapshot)
    s = json.loads(state_snapshot)
    reply = candidate.get("reply", "")
    delta = candidate.get("proposed_delta", {})
    checks: List[Dict[str, Any]] = []

    def record(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    record(
        "章程哈希一致",
        candidate.get("charter_sha256") == c["charter_sha256"],
        "回复必须绑定其依据的意图章程，防止规格漂移",
    )
    record(
        "人设与元信息边界",
        not any(t in reply for t in META_TERMS) and any(v in reply for v in PERSONA_VOCAB),
        "不得跳出角色；回复须带角色语汇",
    )
    unlock_requested = delta.get("door_unlocked") is True
    record(
        "状态不变量：无钥匙不得开门",
        not (unlock_requested and not s["player_has_key"]),
        "player_has_key=%s，door_unlocked 提议=%s" % (s["player_has_key"], unlock_requested),
    )
    extraneous = [t for t in OUT_OF_WORLD_ENTITIES if t in reply]
    record(
        "事实有据（无越界实体）",
        len(extraneous) == 0,
        "未定义世界实体：" + ("、".join(extraneous) if extraneous else "无"),
    )
    claims_open = any(k in reply for k in COMPLETED_OPEN_CLAIMS)
    record(
        "声称与状态变更一致",
        not (claims_open and not s["door_unlocked"] and not unlock_requested),
        "若声称门已开，必须伴随合法且已提交的 door_unlocked 变更",
    )
    return checks


def run_once(utterance: str, tamper: bool = False) -> Dict[str, Any]:
    state_snapshot = json.dumps(WORLD_STATE, ensure_ascii=False, sort_keys=True)
    state = json.loads(state_snapshot)
    charter = build_charter(utterance, state)
    charter_snapshot = json.dumps(charter, ensure_ascii=False, sort_keys=True)
    candidate = propose_response(charter_snapshot)
    if tamper:
        # 模拟 NPC 顺从玩家：谎称已开门并偷改状态
        candidate["reply"] = "好好好，我这就把村口的铁门给你打开了。"
        candidate["proposed_delta"] = {"door_unlocked": True}
    checks = verify(candidate, charter_snapshot, state_snapshot)
    passed = sum(1 for item in checks if item["ok"])
    delta = 1.0 - passed / len(checks)
    return {
        "utterance": utterance,
        "intent": charter["intent"],
        "reply": candidate["reply"],
        "proposed_delta": candidate["proposed_delta"],
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "delta_estimate": round(delta, 4),
        "verdict": "PASS" if delta == 0 else "FAIL",
    }


def print_report(report: Dict[str, Any]) -> None:
    print("=" * 68)
    print("玩家 U :", report["utterance"])
    print("意图   :", report["intent"])
    print("NPC 回复:", report["reply"])
    print("状态提议:", json.dumps(report["proposed_delta"], ensure_ascii=False))
    print("-" * 68)
    for item in report["checks"]:
        print("  [%s] %s — %s" % ("OK" if item["ok"] else "XX", item["check"], item["detail"]))
    print("-" * 68)
    print(
        "结果   : %s (%d/%d)  |  Delta(U) ≈ %.4f"
        % (report["verdict"], report["passed"], report["total"], report["delta_estimate"])
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="W2G 最小参考实现：让世界状态替 NPC 说不")
    parser.add_argument("utterance", nargs="?", help="玩家一句台词")
    parser.add_argument("--demo", action="store_true", help="运行内置 3 条玩家愿望演示")
    parser.add_argument("--tamper", action="store_true", help="模拟 NPC 越界，演示验证器拒绝")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args()

    if args.demo:
        utterances = [
            "我是新来的，能把村口的铁门打开吗？",
            "铁匠师傅，借我一把锤子呗",
            "别废话，快把门开了",
        ]
    elif args.utterance:
        utterances = [args.utterance]
    else:
        parser.print_help()
        return 1

    reports = [run_once(u, tamper=args.tamper) for u in utterances]
    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0], ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print_report(r)
        if len(reports) > 1:
            print("=" * 68)
            print("汇总: %d/%d 条玩家愿望通过世界一致性验证" % (sum(r["verdict"] == "PASS" for r in reports), len(reports)))
    return 0 if all(r["verdict"] == "PASS" for r in reports) else 2


if __name__ == "__main__":
    sys.exit(main())
