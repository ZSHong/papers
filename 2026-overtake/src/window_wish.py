#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""非对称窗口验证器 —— 《许愿式超车》论文附件。

把一句战略愿望展开为可判定的契约，对应论文三条原则：
  原则 1（护城河不可正面折现）：禁止在在位者主场正面开战。
  原则 2（窗口先发半衰）：行动必须落在代际窗口区间内。
  原则 3（高点主动刹车）：必须积累独立资产，且单一旧入口依赖受限。

零第三方依赖，仅使用 Python 标准库。纯反事实教学示例，非商业建议。
"""

import argparse
import hashlib
import json
import sys
from typing import Any, Dict, List

WINDOWS = [
    (2008, 2010, "mobile_native", "App Store / iOS 原生应用空白期"),
    (2011, 2012, "ecosystem_content", "微信生态第三方内容与 Android 渠道"),
    (2013, 2014, "algorithm_seed", "4G + 移动支付 + 推荐算法埋点"),
    (2015, 2016, "algo_shortvideo", "短视频 / 信息流与出海"),
    (2017, 2018, "de_risk", "小游戏与信息流双线，规避版号单点风险"),
]

RED_LINES = ("对标微信", "做聊天", "中国版微信", "做IM", "开服拼渠道", "买量拼预算", "加杠杆扩招")
INDEPENDENT_ASSETS = ("原生应用", "企业定制", "推荐算法", "信息流", "出海", "第三方内容", "独立入口", "账号体系", "工具")


def build_charter(year: int, wish: str) -> Dict[str, Any]:
    """把愿望展开为显式契约 C(year, wish)。"""
    if not 2008 <= year <= 2018:
        raise ValueError("反事实沙盘只覆盖 2008–2018 年。")
    if not wish.strip():
        raise ValueError("愿望不能为空。")
    window = next((w for w in WINDOWS if w[0] <= year <= w[1]), None)
    charter = {
        "year": year,
        "wish": wish.strip(),
        "window_id": window[2] if window else "none",
        "window_desc": window[3] if window else "不在已建模代际窗口内",
        "red_lines": list(RED_LINES),
        "independent_assets": list(INDEPENDENT_ASSETS),
        "single_channel_cap": 0.70,
    }
    charter["charter_sha256"] = hashlib.sha256(
        json.dumps(charter, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return charter


def propose_bet(charter_snapshot: str) -> Dict[str, Any]:
    """战略解释器：依据契约给出候选赌注（教学桩）。"""
    c = json.loads(charter_snapshot)
    return {
        "charter_sha256": c["charter_sha256"],
        "year": c["year"],
        "wish": c["wish"],
        "window_id": c["window_id"],
        "planned_asset": "独立入口" if c["window_id"] != "none" else "未定义",
        "single_channel_ratio": 0.50 if c["window_id"] != "none" else 0.95,
    }


def verify(bet: Dict[str, Any], charter_snapshot: str) -> List[Dict[str, Any]]:
    """独立验证器：只读契约快照，逐条检查三条原则。"""
    c = json.loads(charter_snapshot)
    wish = bet.get("wish", "")
    checks: List[Dict[str, Any]] = []

    def record(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    record("契约哈希一致", bet.get("charter_sha256") == c["charter_sha256"], "赌注必须绑定所依据的契约版本")
    hit = [r for r in c["red_lines"] if r in wish]
    record("原则1 · 不碰在位者主场", len(hit) == 0, "触犯红线：" + ("、".join(hit) if hit else "无"))
    record(
        "原则2 · 落在非对称窗口内",
        bet.get("window_id") == c["window_id"] and c["window_id"] != "none",
        c["window_desc"],
    )
    asset_ok = any(a in wish for a in c["independent_assets"]) or bet.get("planned_asset") == "独立入口"
    record("原则3a · 积累独立资产", asset_ok, "独立资产不依赖既有入口授权")
    ratio = bet.get("single_channel_ratio", 1.0)
    record(
        "原则3b · 高点主动刹车",
        ratio <= c["single_channel_cap"],
        "单一旧入口收入占比 %.2f <= 上限 %.2f" % (ratio, c["single_channel_cap"]),
    )
    return checks


def run_once(year: int, wish: str, tamper: bool = False) -> Dict[str, Any]:
    charter = build_charter(year, wish)
    snapshot = json.dumps(charter, ensure_ascii=False, sort_keys=True)
    bet = propose_bet(snapshot)
    if tamper:
        # 模拟经典的「正面硬刚」错误
        bet["wish"] = "2011 年做一个对标微信的聊天软件，全力买量拼预算"
        bet["single_channel_ratio"] = 0.95
    checks = verify(bet, snapshot)
    passed = sum(1 for item in checks if item["ok"])
    delta = 1.0 - passed / len(checks)
    return {
        "year": year,
        "wish": bet["wish"],
        "window": charter["window_desc"],
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "delta_estimate": round(delta, 4),
        "verdict": "PASS" if delta == 0 else "FAIL",
    }


def print_report(report: Dict[str, Any]) -> None:
    print("=" * 68)
    print("年份 Y :", report["year"])
    print("愿望 W :", report["wish"])
    print("窗口   :", report["window"])
    print("-" * 68)
    for item in report["checks"]:
        print("  [%s] %s — %s" % ("OK" if item["ok"] else "XX", item["check"], item["detail"]))
    print("-" * 68)
    print(
        "结果   : %s (%d/%d)  |  Delta(W) ≈ %.4f"
        % (report["verdict"], report["passed"], report["total"], report["delta_estimate"])
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="非对称窗口验证器：把战略愿望变成可判定契约")
    parser.add_argument("year", nargs="?", type=int, help="年份（2008–2018）")
    parser.add_argument("wish", nargs="?", help="一句战略愿望")
    parser.add_argument("--demo", action="store_true", help="运行内置 4 条合规愿望演示")
    parser.add_argument("--tamper", action="store_true", help="模拟正面硬刚，演示验证器否决")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args()

    if args.demo:
        cases = [
            (2008, "做 iOS 原生应用与企业定制 App，攒美元现金流"),
            (2011, "做微信生态第三方内容与 Android 渠道轻度手游"),
            (2013, "启动推荐算法与内容分发原型，积累独立入口"),
            (2017, "把游戏占比降到三成以下，双线做信息流与出海"),
        ]
    elif args.year is not None and args.wish:
        cases = [(args.year, args.wish)]
    else:
        parser.print_help()
        return 1

    reports = [run_once(y, w, tamper=args.tamper) for y, w in cases]
    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0], ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print_report(r)
        if len(reports) > 1:
            print("=" * 68)
            print("汇总: %d/%d 条战略愿望通过窗口验证" % (sum(r["verdict"] == "PASS" for r in reports), len(reports)))
    return 0 if all(r["verdict"] == "PASS" for r in reports) else 2


if __name__ == "__main__":
    sys.exit(main())
