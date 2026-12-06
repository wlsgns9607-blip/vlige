# -*- coding: utf-8 -*-
"""
12월 1일 흥국생명(홈) vs 현대건설(어웨이) V-리그 경기 데이터 생성기
- 흥국생명 98 : 91 현대건설 (4세트 경기)
- 네이버 스포츠 경기 기록 / 양팀 전력 비교 / 오늘의 키플레이어 / 선수별 기록 기반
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
    # HKL
    "자스티스": (102, "HKL", 2), "문지윤": (117, "HKL", 71), "킨델란": (101, "HKL", 23),
    "정호영": (104, "HKL", 17), "표승주": (103, "HKL", 19), "정윤주": (108, "HKL", 14),
    "이나연": (111, "HKL", 33), "박수연": (112, "HKL", 20), "신연경": (113, "HKL", 3),
    "이신영": (115, "HKL", 18), "김수지": (106, "HKL", 11), "최은지": (109, "HKL", 7),
    "박민지": (118, "HKL", 12), "이고은": (105, "HKL", 6), "김다은": (116, "HKL", 4),
    "박혜진": (114, "HKL", 13), "임혜림": (107, "HKL", 21),
    # HDEC
    "조던": (202, "HDEC", 21), "메가": (201, "HDEC", 88), "강서우": (204, "HDEC", 11),
    "이예림": (206, "HDEC", 1), "김희진": (205, "HDEC", 15), "정지윤": (215, "HDEC", 13),
    "김다인": (207, "HDEC", 3), "김연견": (210, "HDEC", 8), "이영주": (211, "HDEC", 5),
    "이채영": (203, "HDEC", 2), "구솔": (209, "HDEC", 99), "김사랑": (217, "HDEC", 6),
    "나현수": (212, "HDEC", 9), "배유나": (208, "HDEC", 10), "이한비": (214, "HDEC", 16),
    "한미르": (213, "HDEC", 18),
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
    raw_path = ROOT / "data" / "raw_1201_sets123.txt"
    if not raw_path.exists():
        return []
    text = raw_path.read_text(encoding="utf-8")
    rallies: List[Dict[str, Any]] = []
    rid = 1
    for set_no in (1, 2, 3, 4):
        m = re.search(rf"{set_no}세트 경기종료(.*?){set_no}세트 경기시작", text, re.S)
        if not m:
            continue
        lines = [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]
        # Split by "POINT!" in reverse-chronological order, then reverse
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

        # Each rally ends at a POINT! block; chronological order is reversed
        # Note: lines before the first POINT! are the final point's header
        prev_hkl, prev_hdec = 0, 0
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
            scorer = last_ev["t"] if last_ev["ok"] else ("HDEC" if last_ev["t"] == "HKL" else "HKL")
            if scorer == "HKL":
                prev_hkl += 1
            else:
                prev_hdec += 1
            if len(scores) >= 2:
                if scorer == "HKL":
                    prev_hkl = max(prev_hkl, scores[0])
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
                "score_hkl": prev_hkl,
                "score_hdec": prev_hdec,
                "score_home": prev_hkl,
                "score_away": prev_hdec,
                "score": {"HKL": prev_hkl, "HDEC": prev_hdec},
                "landing": [85, 25] if scorer == "HKL" else [15, 25],
                "events": events,
            })
            rid += 1
    return rallies


def build_scenarios(rallies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    scenarios: List[Dict[str, Any]] = []
    sid = 1
    for set_no in (1, 2, 3, 4):
        set_rallies = [r for r in rallies if r["set_no"] == set_no and r["cause"] in ("kill", "block", "serve")]
        # Pick 5 highlight rallies per set (spread across the set or longest rallies)
        if len(set_rallies) > 5:
            step = len(set_rallies) / 5.0
            picks = [set_rallies[int(i * step)] for i in range(5)]
        else:
            picks = set_rallies[:5]
        for idx, r in enumerate(picks, 1):
            atk_team = r["scorer"]
            def_team = "HDEC" if atk_team == "HKL" else "HKL"
            last_ev = r["events"][-1]
            scorer_name = last_ev["n"]
            action_txt = last_ev["a"]
            sh, sa = r["score_home"], r["score_away"]
            scenarios.append({
                "id": sid,
                "set_no": set_no,
                "code": f"SET{set_no}_HL{idx}",
                "title": f"🔥 [{set_no}세트 HL{idx}] {scorer_name} {action_txt} ({sh}:{sa})",
                "subtitle": f"{set_no}세트 {sh}:{sa} | " + " → ".join(f"{e['n']} {e['a']}" for e in r["events"][-3:]),
                "attack_team": atk_team,
                "sort_order": sid - 1,
                "phases": [
                    {
                        "name": "리시브/디그 & 세트 연결",
                        "dur": 1200,
                        "moves": [
                            {"who": "atk.S", "to": [25, 48], "delay": 0, "end": 0.45},
                            {"who": "atk.OH1", "to": [75, 22], "delay": 0.1, "end": 0.85, "trail": True},
                            {"who": "atk.OP", "to": [78, 72], "delay": 0.1, "end": 0.85},
                            {"who": "def.MB1", "to": [18, 45], "delay": 0.2, "end": 0.9},
                        ],
                        "ball": [
                            {"from": ["def", 80, 25], "to": ["atk", 25, 48], "h": 22, "delay": 0, "end": 0.48},
                            {"from": ["atk", 25, 48], "to": ["atk", 80, 55], "h": 20, "delay": 0.5, "end": 1.0},
                        ],
                        "focus": "atk.S",
                        "tags": [f"#{set_no}세트", f"#{sh}대{sa}"],
                        "text": f"{set_no}세트 {sh}:{sa} 상황에서 수비 후 세터가 공격수에게 토스를 연결합니다.",
                    },
                    {
                        "name": f"{scorer_name} {action_txt}",
                        "dur": 1200,
                        "moves": [
                            {"who": "atk.OH1", "to": [86, 30], "delay": 0, "end": 0.4, "trail": True},
                            {"who": "def.OH2", "to": [72, 62], "delay": 0.2, "end": 0.8},
                        ],
                        "ball": [
                            {"from": ["atk", 80, 55], "to": ["def", 20, 35], "h": 14, "delay": 0, "end": 0.9},
                        ],
                        "focus": "atk.OH1",
                        "tags": [f"#{set_no}세트", f"#{scorer_name}"],
                        "text": f"{scorer_name} 선수의 {action_txt}! ({sh}:{sa})",
                    },
                ],
            })
            sid += 1
    return scenarios


def main() -> None:
    players: List[Dict[str, Any]] = [
        # 흥국생명 (홈, HKL)
        build_player(102, "HKL", "자스티스", "OH", 2, 4, 23, (19, 45), 42.22, 28.85, (2, 23), (2, 8), (20, 23), (8, 22), (2, 4), 3),
        build_player(117, "HKL", "문지윤", "OP", 15, 4, 18, (14, 34), 41.18, 21.79, (1, 12), (3, 17), (13, 14), (0, 0), (1, 4), 6),
        build_player(101, "HKL", "킨델란", "OP", 23, 4, 13, (9, 28), 32.14, 17.95, (0, 8), (4, 14), (5, 6), (0, 0), (0, 2), 5),
        build_player(104, "HKL", "정호영", "MB", 17, 4, 11, (10, 19), 52.63, 12.18, (0, 21), (1, 15), (3, 3), (0, 0), (2, 2), 1),
        build_player(103, "HKL", "표승주", "OH", 19, 4, 10, (7, 18), 38.89, 11.54, (1, 11), (2, 12), (11, 12), (10, 23), (1, 7), 3),
        build_player(108, "HKL", "정윤주", "OH", 14, 2, 2, (2, 9), 22.22, 5.77, (0, 0), (0, 3), (0, 1), (0, 1), (0, 0), 0),
        build_player(111, "HKL", "이나연", "S", 33, 4, 1, (1, 3), 33.33, 1.92, (0, 13), (0, 10), (9, 11), (0, 1), (44, 117), 0),
        build_player(112, "HKL", "박수연", "L", 20, 4, 0, (0, 0), None, None, (0, 0), (0, 0), (9, 11), (9, 33), (4, 6), 0),
        build_player(113, "HKL", "신연경", "L", 3, 4, 0, (0, 0), None, None, (0, 0), (0, 0), (9, 11), (0, 0), (2, 4), 0),
        build_player(115, "HKL", "이신영", "OH", 18, 3, 0, (0, 0), None, None, (0, 3), (0, 0), (1, 1), (0, 0), (0, 0), 2),
        build_player(106, "HKL", "김수지", "MB", 11, 2, 0, (0, 0), None, None, (0, 0), (0, 1), (0, 0), (0, 0), (0, 1), 0),
        build_player(109, "HKL", "최은지", "OH", 9, 2, 0, (0, 0), None, None, (0, 4), (0, 0), (2, 2), (0, 2), (1, 1), 1),
        build_player(118, "HKL", "박민지", "OH", 12, 1, 0, (0, 0), None, None, (0, 1), (0, 0), (1, 1), (0, 0), (0, 0), 0),
        build_player(105, "HKL", "이고은", "S", 6, 1, 0, (0, 0), None, None, (0, 1), (0, 0), (0, 1), (0, 0), (2, 5), 0),
        build_player(116, "HKL", "김다은", "OH", 4, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(114, "HKL", "박혜진", "S", 13, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(107, "HKL", "임혜림", "MB", 21, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),

        # 현대건설 (어웨이, HDEC)
        build_player(202, "HDEC", "조던", "OH", 21, 4, 25, (21, 51), 41.18, 34.23, (1, 14), (3, 12), (11, 14), (6, 24), (0, 2), 4),
        build_player(201, "HDEC", "메가", "OP", 88, 4, 21, (19, 50), 38.0, 33.56, (1, 16), (1, 11), (13, 17), (2, 2), (0, 5), 5),
        build_player(204, "HDEC", "강서우", "MB", 11, 4, 8, (4, 8), 50.0, 5.37, (2, 15), (2, 10), (3, 5), (0, 0), (0, 1), 2),
        build_player(206, "HDEC", "이예림", "OH", 1, 4, 7, (7, 18), 38.89, 12.08, (0, 13), (0, 3), (18, 18), (10, 17), (1, 3), 3),
        build_player(205, "HDEC", "김희진", "MB", 4, 4, 4, (4, 6), 66.67, 4.03, (0, 10), (0, 6), (2, 2), (0, 0), (0, 3), 1),
        build_player(215, "HDEC", "정지윤", "OH", 17, 4, 4, (4, 12), 33.33, 8.05, (0, 1), (0, 1), (2, 2), (0, 3), (0, 0), 0),
        build_player(207, "HDEC", "김다인", "S", 3, 4, 1, (0, 1), None, 0.67, (0, 17), (1, 13), (15, 16), (0, 0), (52, 122), 3),
        build_player(210, "HDEC", "김연견", "L", 8, 4, 0, (0, 0), None, None, (0, 0), (0, 0), (9, 12), (0, 0), (2, 9), 0),
        build_player(211, "HDEC", "이영주", "L", 5, 4, 0, (0, 0), None, None, (0, 0), (0, 0), (4, 7), (12, 32), (2, 9), 0),
        build_player(203, "HDEC", "이채영", "OH", 2, 4, 0, (0, 1), None, 0.67, (0, 4), (0, 0), (4, 7), (4, 8), (0, 1), 1),
        build_player(209, "HDEC", "구솔", "S", 99, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 1), (0, 0), (0, 1), 0),
        build_player(217, "HDEC", "김사랑", "S", 14, 1, 0, (0, 0), None, None, (0, 1), (0, 0), (0, 0), (0, 0), (0, 0), 1),
        build_player(212, "HDEC", "나현수", "OP", 9, 1, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(208, "HDEC", "배유나", "MB", 10, 1, 0, (0, 2), None, 1.34, (0, 1), (0, 1), (1, 1), (0, 0), (0, 2), 0),
        build_player(214, "HDEC", "이한비", "OH", 16, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(213, "HDEC", "한미르", "OH", 18, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
    ]

    rallies = parse_rallies()
    data = {
        "match_info": {
            "date": "2024-12-01",
            "alt_date": "2026-12-01",
            "day": "일",
            "time": "19:00",
            "league": "2024-2025 V-리그 여자부 2R",
            "venue": "인천삼산월드체육관",
            "title": "[흥국생명 vs 현대건설] V-리그 전술 분석 & 리뷰 판",
            "home_team": "HKL",
            "away_team": "HDEC",
            "result_text": "흥국생명 3 : 1 현대건설 (총득점 98 : 91)",
            "set_scores": "25:17, 19:25, 29:27, 25:22",
            "total_score": "98 : 91",
        },
        "teams": [
            {
                "id": "HKL",
                "name": "흥국생명 핑크스파이더스",
                "short_name": "흥국생명",
                "primary_color": "#EC008C",
                "accent_color": "#FF69B4",
                "bg_color": "#2A1424",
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
            {"set_no": 1, "hkl_score": 25, "hdec_score": 17, "winner": "HKL", "score_home": 25, "score_away": 17},
            {"set_no": 2, "hkl_score": 19, "hdec_score": 25, "winner": "HDEC", "score_home": 19, "score_away": 25},
            {"set_no": 3, "hkl_score": 29, "hdec_score": 27, "winner": "HKL", "score_home": 29, "score_away": 27},
            {"set_no": 4, "hkl_score": 25, "hdec_score": 22, "winner": "HKL", "score_home": 25, "score_away": 22},
        ],
        "lineups": {
            "HKL": {"S": 111, "OH1": 102, "OH2": 103, "OP": 117, "MB1": 104, "MB2": 106, "L": 112},
            "HDEC": {"S": 207, "OH1": 202, "OH2": 206, "OP": 201, "MB1": 204, "MB2": 205, "L": 211},
        },
        "set_lineups": {},
        "summary": {
            "HKL": {
                "attack_pct": 39.7,
                "attack_pts": 62,
                "block_pts": 12,
                "serve_pts": 4,
                "opp_errors": 20,
                "dig_made": 83,
                "receive_made": 27,
                "set_made": 59,
                "errors": 21,
                "total_pts": 98,
            },
            "HDEC": {
                "attack_pct": 39.6,
                "attack_pts": 59,
                "block_pts": 7,
                "serve_pts": 4,
                "opp_errors": 21,
                "dig_made": 82,
                "receive_made": 34,
                "set_made": 57,
                "errors": 20,
                "total_pts": 91,
            },
        },
        "key_players": {
            "HKL": {
                "points": {"name": "자스티스", "value": 23},
                "attack": {"name": "자스티스", "value": 19},
                "serve": {"name": "자스티스", "value": 2},
                "block": {"name": "킨델란", "value": 4},
                "dig": {"name": "자스티스", "value": 20},
                "receive": {"name": "표승주", "value": 10},
                "set": {"name": "이나연", "value": 44},
            },
            "HDEC": {
                "points": {"name": "조던", "value": 25},
                "attack": {"name": "조던", "value": 21},
                "serve": {"name": "강서우", "value": 2},
                "block": {"name": "조던", "value": 3},
                "dig": {"name": "이예림", "value": 18},
                "receive": {"name": "이영주", "value": 12},
                "set": {"name": "김다인", "value": 52},
            },
        },
        "best_players": {},
        "set_stats": [],
        "rallies": rallies,
        "scenarios": build_scenarios(rallies),
    }

    out_path = ROOT / "js" / "data_1201.js"
    js_content = (
        "// 12월 01일 흥국생명(홈) vs 현대건설(어웨이) 전술 분석 데이터\n"
        "window.BOOTSTRAP_1201 = "
        + json.dumps(data, ensure_ascii=False, indent=2)
        + ";\n"
        "window.MATCHES = window.MATCHES || {};\n"
        "window.MATCHES['2024-12-01'] = window.BOOTSTRAP_1201;\n"
        "window.MATCHES['2026-12-01'] = window.BOOTSTRAP_1201;\n"
    )
    out_path.write_text(js_content, encoding="utf-8")
    print(f"Generated {out_path} ({len(players)} players)")


if __name__ == "__main__":
    main()
