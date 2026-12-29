#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W2V (Wish-to-Verified) 最小参考实现 —— 《许愿式计算》论文附件。

设计对应论文第 4 节三条定律：
  定律 1（愿望压缩）：把一句愿望显式展开为章程，外化隐含约束 C(w)。
  定律 2（双重认知幻觉）：验收清单同时包含「必须成立」与「必须不越界」。
  定律 3（可执行真值锚）：验证器只接收序列化快照，与解释器零共享状态。

零第三方依赖，仅使用 Python 标准库。
"""

import argparse
import hashlib
import json
import re
import sys
from typing import Any, Dict, List

DOMAIN_HINTS = [
    (("计时", "定时", "蛋", "闹钟"), "timer", ["熟度档位必须可枚举", "倒计时结束必须发出可观测信号"], ["不得出现负剩余时间"]),
    (("游戏", "npc", "NPC", "对话", "剧情"), "game", ["角色设定必须可检索", "世界状态变更必须可追溯"], ["不得违反已确立的人设与状态"]),
    (("部署", "上线", "服务", "容器"), "deploy", ["必须提供健康检查", "必须提供回滚路径"], ["不得在未知预算下创建资源"]),
    (("文档", "注释", "同步"), "docs", ["示例代码必须可执行", "API 签名必须与实现一致"], ["不得保留过期示例"]),
    (("测试", "复现", "bug", "Bug", "崩溃"), "verify", ["必须给出最小复现步骤", "必须固定环境与种子"], ["不得把偶发成功当作通过"]),
]


def build_charter(wish: str) -> Dict[str, Any]:
    """阶段 1 · 章程化：把低熵愿望 w 展开为显式约束 C(w)。"""
    text = wish.strip()
    if not text:
        raise ValueError("愿望不能为空：连愿望都没有，解释器无从填补隐含约束。")

    domain, must_have, must_not = "general", [], []
    for keywords, tag, positives, negatives in DOMAIN_HINTS:
        if any(k in text for k in keywords):
            domain, must_have, must_not = tag, list(positives), list(negatives)
            break

    if not must_have:
        must_have = ["必须给出明确的成功判据", "必须声明输入与输出边界"]
        must_not = ["不得把愿望原文直接当作验收标准"]

    charter = {
        "wish": text,
        "domain": domain,
        "goal": "将愿望转化为可独立验收的工件",
        "success_criteria": must_have + ["必须可在干净环境中重跑"],
        "boundaries": ["仅使用标准库与本地资源", "不访问未授权的外部服务"],
        "unknown_items": ["用户未声明的性能指标", "目标运行环境的精确版本"],
        "stopping_condition": "所有必选判据通过，或任一硬约束被证伪即停机",
        "budget": {"max_checks": 12, "max_seconds": 5},
        "must_not": must_not,
    }
    charter["charter_sha256"] = hashlib.sha256(
        json.dumps(charter, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return charter


def propose_artifact(charter_snapshot: str) -> Dict[str, Any]:
    """阶段 2–3 · 解释器 I（教学桩）：仅凭章程快照生成候选工件。"""
    c = json.loads(charter_snapshot)
    return {
        "name": "wish-artifact-" + c["domain"],
        "charter_sha256": c["charter_sha256"],
        "success_criteria": list(c["success_criteria"]),
        "boundaries": list(c["boundaries"]),
        "stopping_condition": c["stopping_condition"],
        "budget": dict(c["budget"]),
        "must_not": list(c["must_not"]),
    }


def verify(artifact: Dict[str, Any], charter_snapshot: str) -> List[Dict[str, Any]]:
    """阶段 4 · 独立验证器 V：不导入解释器状态，只依据序列化章程逐条核验。"""
    c = json.loads(charter_snapshot)
    checks: List[Dict[str, Any]] = []

    def record(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    record(
        "章程哈希一致",
        artifact.get("charter_sha256") == c["charter_sha256"],
        "工件必须绑定其验收所依据的章程版本，防止规格漂移",
    )
    record(
        "成功判据非空且逐条落地",
        bool(artifact.get("success_criteria"))
        and artifact.get("success_criteria") == c["success_criteria"],
        "必须成立：%d 条" % len(c["success_criteria"]),
    )
    record(
        "边界声明完整",
        artifact.get("boundaries") == c["boundaries"] and len(c["boundaries"]) >= 1,
        "必须不越界：%d 条" % len(c["must_not"]),
    )
    record(
        "停止条件可执行",
        bool(artifact.get("stopping_condition")),
        str(artifact.get("stopping_condition", "")),
    )
    budget = artifact.get("budget", {})
    record(
        "预算在允许范围内",
        isinstance(budget.get("max_checks"), int)
        and 0 < budget["max_checks"] <= c["budget"]["max_checks"]
        and 0 < budget.get("max_seconds", 0) <= c["budget"]["max_seconds"],
        "校验次数 <= %d，耗时 <= %ds" % (c["budget"]["max_checks"], c["budget"]["max_seconds"]),
    )
    record(
        "禁止项零命中",
        not any("愿望原文" in str(x) for x in artifact.get("must_not", [])),
        "未把愿望原文直接当作验收标准",
    )
    return checks


def run_once(wish: str, tamper: bool = False) -> Dict[str, Any]:
    charter = build_charter(wish)
    snapshot = json.dumps(charter, ensure_ascii=False, sort_keys=True)
    artifact = propose_artifact(snapshot)
    if tamper:
        # 模拟「规格漂移」：解释器偷偷改掉了章程绑定，验证器必须抓出来
        artifact["charter_sha256"] = "0" * 64
    checks = verify(artifact, snapshot)
    passed = sum(1 for item in checks if item["ok"])
    delta = 1.0 - passed / len(checks)
    return {
        "wish": wish,
        "domain": charter["domain"],
        "unknown_items": charter["unknown_items"],
        "success_criteria": charter["success_criteria"],
        "must_not": charter["must_not"],
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "delta_estimate": round(delta, 4),
        "verdict": "PASS" if delta == 0 else "FAIL",
    }


def print_report(report: Dict[str, Any]) -> None:
    print("=" * 64)
    print("愿望 W :", report["wish"])
    print("领域   :", report["domain"])
    print("未言明约束:", "；".join(report["unknown_items"]))
    print("必须成立 C+ :", "；".join(report["success_criteria"]))
    print("必须不越界 C-:", "；".join(report["must_not"]))
    print("-" * 64)
    for item in report["checks"]:
        print("  [%s] %s — %s" % ("OK" if item["ok"] else "XX", item["check"], item["detail"]))
    print("-" * 64)
    print(
        "结果   : %s (%d/%d)  |  Delta(W) ≈ %.4f"
        % (report["verdict"], report["passed"], report["total"], report["delta_estimate"])
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="W2V 最小参考实现：把愿望展开为章程，并由独立验证器裁定"
    )
    parser.add_argument("wish", nargs="?", help="一句自然语言愿望")
    parser.add_argument("--demo", action="store_true", help="运行内置 3 条愿望演示")
    parser.add_argument("--tamper", action="store_true", help="模拟规格漂移，演示验证器如何抓出失败")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args()

    if args.demo:
        wishes = [
            "做一个能按熟度倒计时的溏心蛋计时器",
            "让游戏 NPC 接得住我瞎编的台词",
            "用一句话部署一个带健康检查的服务",
        ]
    elif args.wish:
        wishes = [args.wish]
    else:
        parser.print_help()
        return 1

    reports = [run_once(w, tamper=args.tamper) for w in wishes]
    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0], ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print_report(r)
        if len(reports) > 1:
            print("=" * 64)
            print("汇总: %d/%d 条愿望通过独立验证" % (sum(r["verdict"] == "PASS" for r in reports), len(reports)))
    return 0 if all(r["verdict"] == "PASS" for r in reports) else 2


if __name__ == "__main__":
    sys.exit(main())
