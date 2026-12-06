# -*- coding: utf-8 -*-
"""
12월 05일 정관장(홈) vs 현대건설(어웨이) V-리그 경기 데이터 생성기
- 정관장 0 : 3 현대건설 (16:25, 18:25, 16:25 / 총득점 50 : 75)
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent


def pct(m: int, t: int) -> Optional[float]:
    return round(m / t * 100, 1) if t else None


def per_set(m: int, sets: int) -> Optional[float]:
    return round(m / sets, 2) if sets else None


def make_comment(p: Dict[str, Any]) -> str:
    if not p["sets_played"]:
        return "이번 경기 출전 기록이 없습니다."
    out = []
    am, at = p["att_made"], p["att_tried"]
    if at >= 10:
        line = f"공격 {am}/{at}(성공률 {p['att_pct']}%), 점유율 {p['att_share']}%."
        if p["att_share"] and p["att_share"] >= 25:
            line += " 팀 공격의 중심축."
        if p["att_pct"] and p["att_pct"] >= 40:
            line += " 효율 높은 결정력."
        elif p["att_pct"] and p["att_pct"] < 33:
            line += " 공격 효율 개선이 과제."
        out.append(line)
    bm, bt = p["blk_made"], p["blk_tried"]
    if bm >= 3:
        out.append(f"블로킹 {bm}득점({bm}/{bt})으로 네트를 장악.")
    elif p["position"] == "MB" and bt >= 10 and bm == 0:
        out.append(f"블로킹 득점 0/{bt} — 네트에서 상대 공격을 끊어내지 못함.")
    sm, st = p["set_made"], p["set_tried"]
    if p["position"] == "S" and st >= 20:
        out.append(f"세트 {sm}/{st}({pct(sm, st)}%)로 공격 배분을 책임.")
    rm, rt = p["rcv_made"], p["rcv_tried"]
    if rt >= 9:
        r = pct(rm, rt)
        if r is not None:
            if p["position"] == "L":
                out.append(f"리시브 정확 {rm}/{rt}({r}%).")
            elif r < 30:
                out.append(f"리시브가 {rm}/{rt}({r}%)로 흔들림.")
            else:
                out.append(f"리시브 {rm}/{rt}({r}%)로 안정적.")
    dm, dt = p["dig_made"], p["dig_tried"]
    if dm >= 10:
        out.append(f"디그 {dm}/{dt}({pct(dm, dt)}%)로 수비 기여.")
    if p["errors"] >= 5:
        out.append(f"범실 {p['errors']}개로 관리가 필요.")
    return " ".join(out) if out else f"{p['sets_played']}세트 출전."


def build_player(
    pid: int,
    team_id: str,
    name: str,
    pos: str,
    num: int,
    sets_played: int,
    points: int,
    att: tuple,
    att_pct: Optional[float],
    att_share: Optional[float],
    srv: tuple,
    blk: tuple,
    dig: tuple,
    rcv: tuple,
    st: tuple,
    errors: int,
) -> Dict[str, Any]:
    p: Dict[str, Any] = {
        "id": pid,
        "team_id": team_id,
        "name": name,
        "position": pos,
        "number": num,
        "sets_played": sets_played,
        "points": points,
        "att_made": att[0],
        "att_tried": att[1],
        "att_pct": att_pct,
        "att_share": att_share,
        "srv_made": srv[0],
        "srv_tried": srv[1],
        "blk_made": blk[0],
        "blk_tried": blk[1],
        "dig_made": dig[0],
        "dig_tried": dig[1],
        "rcv_made": rcv[0],
        "rcv_tried": rcv[1],
        "set_made": st[0],
        "set_tried": st[1],
        "errors": errors,
        "blk_pct": pct(blk[0], blk[1]),
        "dig_pct": pct(dig[0], dig[1]),
        "rcv_pct": pct(rcv[0], rcv[1]),
        "set_pct": pct(st[0], st[1]),
        "srv_pct": pct(srv[0], srv[1]),
        "blk_per_set": per_set(blk[0], sets_played),
        "dig_per_set": per_set(dig[0], sets_played),
    }
    p["comment"] = make_comment(p)
    return p


PLAYER_MAP: Dict[str, Tuple[int, str, int]] = {
    # KGC
    "부키리치": (301, "KGC", 13), "종휘": (302, "KGC", 17), "박은진": (303, "KGC", 6),
    "박혜민": (304, "KGC", 10), "박여름": (305, "KGC", 23), "이지수": (306, "KGC", 18),
    "김아중": (307, "KGC", 2), "이선우": (308, "KGC", 15), "최서현": (309, "KGC", 19),
    "염혜선": (310, "KGC", 3), "최효서": (311, "KGC", 20), "신은지": (312, "KGC", 15),
    "오세인": (313, "KGC", 1), "곽선옥": (314, "KGC", 11), "김다솔": (315, "KGC", 4),
    "김지윤": (316, "KGC", 16), "전다빈": (317, "KGC", 20),
    # HDEC
    "정지윤": (215, "HDEC", 13), "이한비": (214, "HDEC", 28), "조던": (202, "HDEC", 21),
    "나현수": (212, "HDEC", 9), "김다인": (207, "HDEC", 3), "배유나": (208, "HDEC", 10),
    "강서우": (204, "HDEC", 11), "이채영": (203, "HDEC", 2), "김사랑": (217, "HDEC", 6),
    "김연견": (210, "HDEC", 8), "이영주": (211, "HDEC", 5), "구솔": (209, "HDEC", 99),
    "이예림": (206, "HDEC", 1), "정가영": (216, "HDEC", 7), "한미르": (213, "HDEC", 18),
}


def classify_action(line: str) -> Tuple[str, bool]:
    if "서브" in line:
        return "serve", ("성공" in line or "에이스" in line)
    if "리시브" in line:
        return "receive", ("정확" in line or ("실패" not in line and "아" not in line))
    if "세트" in line:
        return "set", ("정확" in line or ("실패" not in line and "오버넷" not in line))
    if "디그" in line:
        return "dig", ("실패" not in line and "라인오버" not in line)
    if "블록킹" in line or "블로킹" in line:
        return "block", ("성공" in line or "유효" in line or "어시스트" in line)
    return "attack", ("성공" in line)


def parse_rallies() -> List[Dict[str, Any]]:
    raw_path = ROOT / "data" / "raw_1205_sets12.txt"
    if not raw_path.exists():
        return []
    text = raw_path.read_text(encoding="utf-8")
    rallies: List[Dict[str, Any]] = []
    rid = 1
    for set_no in (1, 2, 3):
        m = re.search(rf"{set_no}세트 경기종료(.*?){set_no}세트 경기시작", text, re.S)
        if not m:
            continue
        lines = [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]
        blocks: List[List[str]] = []
        cur: List[str] = []
        for ln in lines:
            if ln == "POINT!":
                if cur:
                    blocks.append(cur)
                cur = []
            else:
                cur.append(ln)
        if cur:
            blocks.append(cur)

        prev_kgc, prev_hdec = 0, 0
        rally_no = 0
        for blk in reversed(blocks):
            scores = [int(x.split(":")[1]) for x in blk if x.startswith("현재 점수:")]
            events: List[Dict[str, Any]] = []
            for ln in reversed(blk):
                if ln.startswith("현재 점수:") or ln in ("팀득점", "팀실점", "타임") or ln.startswith("IN") or ln.startswith("OUT") or ln.endswith("IN") or ln.endswith("OUT") or ln.isdigit():
                    continue
                for pname, (pid, team, num) in PLAYER_MAP.items():
                    if pname in ln:
                        cat, ok = classify_action(ln)
                        events.append({"t": team, "n": pname, "num": num, "a": ln, "c": cat, "ok": ok, "pid": pid})
                        break
            if not events:
                continue
            rally_no += 1
            last_ev = events[-1]
            scorer = last_ev["t"] if last_ev["ok"] else ("HDEC" if last_ev["t"] == "KGC" else "KGC")
            if scorer == "KGC":
                prev_kgc += 1
            else:
                prev_hdec += 1
            if len(scores) >= 2:
                if scorer == "KGC":
                    prev_kgc = max(prev_kgc, scores[0])
                else:
                    prev_hdec = max(prev_hdec, scores[-1])
            srv_ev = next((e for e in events if e["c"] == "serve"), events[0])
            cause = "serve" if last_ev["c"] == "serve" and last_ev["ok"] else ("block" if last_ev["c"] == "block" and last_ev["ok"] else ("error" if not last_ev["ok"] else "kill"))
            rallies.append({
                "id": rid,
                "set_no": set_no,
                "rally_no": rally_no,
                "scorer": scorer,
                "server": srv_ev["n"],
                "server_team": srv_ev["t"],
                "cause": cause,
                "score_kgc": prev_kgc,
                "score_hdec": prev_hdec,
                "score_home": prev_kgc,
                "score_away": prev_hdec,
                "score": {"KGC": prev_kgc, "HDEC": prev_hdec},
                "landing": [85, 25] if scorer == "KGC" else [15, 25],
                "events": events,
            })
            rid += 1
    return rallies


def build_scenarios(rallies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """정지윤 선수 득점 랠리(공격/블로킹/서브)만 실제 플레이 유형에 맞춰 시뮬레이션 시나리오로 생성한다."""
    scenarios: List[Dict[str, Any]] = []
    sid = 1
    for r in rallies:
        last_ev = r["events"][-1]
        if not (r["scorer"] == "HDEC" and last_ev["n"] == "정지윤" and last_ev["ok"]):
            continue
        set_no = r["set_no"]
        action_txt = last_ev["a"]
        sh, sa = r["score_home"], r["score_away"]
        chain = " → ".join(f"{e['n']} {e['a']}" for e in r["events"][-4:])

        if "블록킹" in action_txt or "블로킹" in action_txt:
            phases = [
                {
                    "name": "상대 공격 전개 & 블로킹 위치 이동",
                    "dur": 1100,
                    "moves": [
                        {"who": "def.S", "to": [75, 45], "delay": 0, "end": 0.45},
                        {"who": "def.OHF", "to": [80, 22], "delay": 0.1, "end": 0.85, "trail": True},
                        {"who": "atk.OH1", "to": [86, 22], "delay": 0.15, "end": 0.9, "trail": True},
                        {"who": "atk.MBF", "to": [86, 36], "delay": 0.2, "end": 0.9},
                    ],
                    "ball": [
                        {"from": ["def", 25, 50], "to": ["def", 75, 45], "h": 18, "delay": 0, "end": 0.45},
                        {"from": ["def", 75, 45], "to": ["def", 80, 22], "h": 20, "delay": 0.48, "end": 0.95},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#정지윤블로킹", f"#{sh}대{sa}"],
                    "text": f"{set_no}세트 {sh}:{sa} 상황에서 상대 공격을 앞두고 정지윤이 네트 앞으로 블로킹 이동합니다.",
                },
                {
                    "name": action_txt,
                    "dur": 1100,
                    "moves": [
                        {"who": "atk.OH1", "to": [88, 22], "delay": 0, "end": 0.45, "trail": True},
                        {"who": "def.L", "to": [55, 32], "delay": 0.2, "end": 0.85},
                    ],
                    "ball": [
                        {"from": ["def", 80, 22], "to": ["atk", 88, 22], "h": 10, "delay": 0, "end": 0.35},
                        {"from": ["atk", 88, 22], "to": ["def", 45, 28], "h": 14, "delay": 0.38, "end": 0.95},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#블로킹득점"],
                    "text": f"{action_txt}! 정지윤의 완벽한 셧아웃 블로킹 득점 ({sh}:{sa})",
                },
            ]
        elif "서브" in action_txt:
            phases = [
                {
                    "name": "서브 준비 & 토스",
                    "dur": 1000,
                    "moves": [
                        {"who": "atk.OH1", "to": [-6, 22], "delay": 0, "end": 0.7, "trail": True},
                        {"who": "def.L", "to": [28, 55], "delay": 0.1, "end": 0.8},
                        {"who": "def.OHB", "to": [24, 22], "delay": 0.1, "end": 0.8},
                    ],
                    "ball": [
                        {"from": ["atk", -6, 22], "to": ["atk", -4, 22], "h": 12, "delay": 0.5, "end": 0.95},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#정지윤서브", f"#{sh}대{sa}"],
                    "text": f"{set_no}세트 {sh}:{sa} 상황에서 정지윤이 서브 라인에 섭니다.",
                },
                {
                    "name": action_txt,
                    "dur": 1200,
                    "moves": [
                        {"who": "atk.OH1", "to": [8, 24], "delay": 0, "end": 0.5, "trail": True},
                        {"who": "def.OHB", "to": [22, 68], "delay": 0.3, "end": 0.9},
                    ],
                    "ball": [
                        {"from": ["atk", -4, 22], "to": ["def", 18, 68], "h": 16, "delay": 0, "end": 0.9},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#서브에이스"],
                    "text": f"{action_txt}! 정지윤의 서브 득점 성공 ({sh}:{sa})",
                },
            ]
        else:
            phases = [
                {
                    "name": "수비 & 김다인 세트 연결",
                    "dur": 1150,
                    "moves": [
                        {"who": "atk.L", "to": [28, 52], "delay": 0, "end": 0.4},
                        {"who": "atk.S", "to": [72, 46], "delay": 0.05, "end": 0.5, "trail": True},
                        {"who": "atk.OH1", "to": [76, 18], "delay": 0.15, "end": 0.85, "trail": True},
                        {"who": "def.MBF", "to": [86, 26], "delay": 0.25, "end": 0.9},
                    ],
                    "ball": [
                        {"from": ["def", 78, 30], "to": ["atk", 28, 52], "h": 20, "delay": 0, "end": 0.42},
                        {"from": ["atk", 28, 52], "to": ["atk", 72, 46], "h": 18, "delay": 0.45, "end": 0.75},
                        {"from": ["atk", 72, 46], "to": ["atk", 82, 18], "h": 20, "delay": 0.78, "end": 1.0},
                    ],
                    "focus": "atk.S",
                    "tags": [f"#{set_no}세트", "#정지윤득점", f"#{sh}대{sa}"],
                    "text": f"{set_no}세트 {sh}:{sa} 상황에서 수비 후 레프트 정지윤에게 토스가 올라갑니다.",
                },
                {
                    "name": action_txt,
                    "dur": 1150,
                    "moves": [
                        {"who": "atk.OH1", "to": [85, 18], "delay": 0, "end": 0.45, "trail": True},
                        {"who": "def.L", "to": [26, 62], "delay": 0.2, "end": 0.85},
                    ],
                    "ball": [
                        {"from": ["atk", 82, 18], "to": ["def", 20, 62], "h": 14, "delay": 0, "end": 0.9},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#정지윤"],
                    "text": f"{action_txt}! 정지윤 득점 성공 ({sh}:{sa})",
                },
            ]

        scenarios.append({
            "id": sid,
            "set_no": set_no,
            "code": f"SET{set_no}_JJY_{sid}",
            "title": f"🔥 [{set_no}세트 정지윤] {action_txt} ({sh}:{sa})",
            "subtitle": f"{set_no}세트 {sh}:{sa} | {chain}",
            "attack_team": "HDEC",
            "sort_order": sid - 1,
            "phases": phases,
        })
        sid += 1
    return scenarios


def main() -> None:
    players: List[Dict[str, Any]] = [
        # 정관장 (홈, KGC)
        build_player(301, "KGC", "부키리치", "OP", 33, 3, 11, (11, 31), 35.48, 32.63, (0, 7), (0, 0), (6, 7), (7, 14), (0, 3), 5),
        build_player(302, "KGC", "종휘", "OH", 19, 3, 8, (6, 21), 28.57, 22.11, (1, 8), (1, 4), (6, 10), (6, 15), (0, 0), 3),
        build_player(303, "KGC", "박은진", "MB", 6, 3, 6, (2, 10), 20.0, 10.53, (0, 7), (4, 17), (1, 1), (0, 0), (3, 8), 2),
        build_player(304, "KGC", "박혜민", "OH", 10, 3, 3, (3, 18), 16.67, 18.95, (0, 7), (0, 5), (5, 6), (1, 9), (0, 1), 4),
        build_player(305, "KGC", "박여름", "OH", 18, 2, 3, (1, 6), 16.67, 6.32, (1, 4), (1, 4), (1, 1), (0, 8), (1, 2), 1),
        build_player(306, "KGC", "이지수", "MB", 12, 2, 2, (2, 6), 33.33, 6.32, (0, 4), (0, 11), (1, 1), (0, 0), (0, 0), 2),
        build_player(307, "KGC", "김아중", "L", 5, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (9, 11), (3, 13), (2, 6), 0),
        build_player(308, "KGC", "이선우", "MB", 7, 3, 0, (0, 0), None, None, (0, 6), (0, 4), (2, 2), (0, 1), (0, 3), 0),
        build_player(309, "KGC", "최서현", "S", 2, 3, 0, (0, 2), None, 2.11, (0, 3), (0, 4), (6, 7), (0, 0), (10, 42), 0),
        build_player(310, "KGC", "염혜선", "S", 3, 2, 0, (0, 0), None, None, (0, 3), (0, 2), (6, 6), (0, 0), (5, 25), 0),
        build_player(311, "KGC", "최효서", "L", 1, 2, 0, (0, 0), None, None, (0, 0), (0, 0), (1, 1), (0, 4), (1, 4), 0),
        build_player(312, "KGC", "신은지", "OP", 15, 1, 0, (0, 0), None, None, (0, 1), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(313, "KGC", "오세인", "OH", 14, 1, 0, (0, 1), None, 1.05, (0, 2), (0, 2), (0, 0), (0, 0), (0, 0), 0),
        build_player(314, "KGC", "곽선옥", "OH", 11, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(315, "KGC", "김다솔", "S", 4, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(316, "KGC", "김지윤", "OH", 16, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(317, "KGC", "전다빈", "OH", 20, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),

        # 현대건설 (어웨이, HDEC)
        build_player(215, "HDEC", "정지윤", "OH", 13, 3, 16, (10, 24), 41.67, 25.53, (1, 6), (5, 12), (5, 7), (2, 5), (0, 2), 2),
        build_player(214, "HDEC", "이한비", "OH", 16, 3, 13, (10, 22), 45.45, 23.4, (2, 17), (1, 2), (6, 6), (11, 26), (3, 9), 5),
        build_player(202, "HDEC", "조던", "OH", 21, 3, 11, (11, 22), 50.0, 23.4, (0, 4), (0, 4), (3, 4), (0, 0), (0, 3), 3),
        build_player(212, "HDEC", "나현수", "OP", 9, 3, 8, (7, 15), 46.67, 15.96, (0, 0), (1, 8), (1, 1), (0, 0), (0, 0), 2),
        build_player(207, "HDEC", "김다인", "S", 3, 3, 3, (1, 1), 100.0, 1.06, (1, 12), (1, 3), (9, 14), (0, 1), (21, 43), 0),
        build_player(208, "HDEC", "배유나", "MB", 10, 3, 3, (2, 5), 40.0, 5.32, (0, 8), (1, 11), (4, 5), (0, 0), (0, 1), 0),
        build_player(204, "HDEC", "강서우", "MB", 11, 3, 2, (2, 5), 40.0, 5.32, (0, 9), (0, 6), (4, 4), (0, 0), (0, 0), 4),
        build_player(203, "HDEC", "이채영", "OH", 2, 3, 1, (0, 0), None, None, (1, 11), (0, 0), (5, 5), (0, 0), (0, 0), 1),
        build_player(217, "HDEC", "김사랑", "S", 6, 3, 0, (0, 0), None, None, (0, 6), (0, 0), (2, 2), (0, 0), (10, 25), 0),
        build_player(210, "HDEC", "김연견", "L", 8, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (16, 18), (0, 0), (3, 8), 0),
        build_player(211, "HDEC", "이영주", "L", 5, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (2, 2), (6, 15), (2, 6), 0),
        build_player(209, "HDEC", "구솔", "S", 99, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(206, "HDEC", "이예림", "OH", 1, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(216, "HDEC", "정가영", "OH", 7, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(213, "HDEC", "한미르", "OH", 18, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
    ]

    rallies = parse_rallies()
    data = {
        "match_info": {
            "date": "2024-12-05",
            "alt_date": "2026-12-05",
            "day": "목",
            "time": "16:00",
            "league": "2024-2025 V-리그 여자부 2R",
            "venue": "대전충무체육관",
            "title": "[정관장 vs 현대건설] V-리그 전술 분석 & 리뷰 판",
            "home_team": "KGC",
            "away_team": "HDEC",
            "result_text": "정관장 0 : 3 현대건설 (총득점 50 : 75)",
            "set_scores": "16:25, 18:25, 16:25",
            "total_score": "50 : 75",
        },
        "teams": [
            {
                "id": "KGC",
                "name": "정관장 레드스파크스",
                "short_name": "정관장",
                "primary_color": "#E2252B",
                "accent_color": "#FF8A5B",
                "bg_color": "#2A1A1E",
                "is_home": 1,
            },
            {
                "id": "HDEC",
                "name": "현대건설 힐스테이트",
                "short_name": "현대건설",
                "primary_color": "#002D62",
                "accent_color": "#7BAFD4",
                "bg_color": "#122030",
                "is_home": 0,
            },
        ],
        "players": players,
        "sets": [
            {"set_no": 1, "kgc_score": 16, "hdec_score": 25, "winner": "HDEC", "score_home": 16, "score_away": 25},
            {"set_no": 2, "kgc_score": 18, "hdec_score": 25, "winner": "HDEC", "score_home": 18, "score_away": 25},
            {"set_no": 3, "kgc_score": 16, "hdec_score": 25, "winner": "HDEC", "score_home": 16, "score_away": 25},
        ],
        "lineups": {
            "KGC": {"S": 309, "OH1": 302, "OH2": 304, "OP": 301, "MB1": 303, "MB2": 306, "L": 307},
            "HDEC": {"S": 207, "OH1": 215, "OH2": 214, "OP": 212, "MB1": 208, "MB2": 204, "L": 210},
        },
        "set_lineups": {},
        "summary": {
            "KGC": {
                "attack_pct": 26.3,
                "attack_pts": 25,
                "block_pts": 6,
                "serve_pts": 2,
                "opp_errors": 17,
                "dig_made": 44,
                "receive_made": 17,
                "set_made": 22,
                "errors": 18,
                "total_pts": 50,
            },
            "HDEC": {
                "attack_pct": 45.7,
                "attack_pts": 43,
                "block_pts": 9,
                "serve_pts": 5,
                "opp_errors": 18,
                "dig_made": 57,
                "receive_made": 19,
                "set_made": 39,
                "errors": 17,
                "total_pts": 75,
            },
        },
        "key_players": {
            "KGC": {
                "points": {"name": "부키리치", "value": 11},
                "attack": {"name": "부키리치", "value": 11},
                "serve": {"name": "박여름", "value": 1},
                "block": {"name": "박은진", "value": 4},
                "dig": {"name": "김아중", "value": 9},
                "receive": {"name": "부키리치", "value": 7},
                "set": {"name": "최서현", "value": 10},
            },
            "HDEC": {
                "points": {"name": "정지윤", "value": 16},
                "attack": {"name": "조던", "value": 11},
                "serve": {"name": "이한비", "value": 2},
                "block": {"name": "정지윤", "value": 5},
                "dig": {"name": "김연견", "value": 16},
                "receive": {"name": "이한비", "value": 11},
                "set": {"name": "김다인", "value": 21},
            },
        },
        "best_players": {
            "KGC": [
                {"rank": 1, "name": "종휘", "votes": 66, "pct": 36},
                {"rank": 2, "name": "박혜민", "votes": 48, "pct": 26},
                {"rank": 3, "name": "최서현", "votes": 30, "pct": 16},
            ],
            "HDEC": [
                {"rank": 1, "name": "정지윤", "votes": 231, "pct": 60},
                {"rank": 2, "name": "이한비", "votes": 73, "pct": 18},
                {"rank": 3, "name": "조던", "votes": 39, "pct": 10},
            ],
        },
        "set_stats": [],
        "rallies": rallies,
        "scenarios": build_scenarios(rallies),
    }

    out_path = ROOT / "js" / "data_1205.js"
    js_content = (
        "// 12월 05일 정관장(홈) vs 현대건설(어웨이) 전술 분석 데이터\n"
        "window.BOOTSTRAP_1205 = "
        + json.dumps(data, ensure_ascii=False, indent=2)
        + ";\n"
        "window.MATCHES = window.MATCHES || {};\n"
        "window.MATCHES['2024-12-05'] = window.BOOTSTRAP_1205;\n"
        "window.MATCHES['2026-12-05'] = window.BOOTSTRAP_1205;\n"
    )
    out_path.write_text(js_content, encoding="utf-8")
    print(f"Generated {out_path} ({len(players)} players)")


if __name__ == "__main__":
    main()
