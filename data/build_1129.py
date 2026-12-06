# -*- coding: utf-8 -*-
"""
11월 29일 SOOP(홈) vs 한국도로공사(어웨이) V-리그 경기 데이터 생성기
- SOOP 3 : 0 한국도로공사 (25:22, 25:22, 25:22 / 총득점 75 : 66)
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
    # SOOP
    "이즈쉬에": (801, "SOOP", 16), "박은서": (802, "SOOP", 13), "오드리아나": (803, "SOOP", 2),
    "고의정": (804, "SOOP", 10), "하혜진": (805, "SOOP", 77), "고예림": (806, "SOOP", 17),
    "박수빈": (807, "SOOP", 15), "유가람": (808, "SOOP", 21), "전하리": (809, "SOOP", 20),
    "한다혜": (810, "SOOP", 4), "임주은": (811, "SOOP", 5),
    # KEC
    "모마": (401, "KEC", 99), "강소휘": (402, "KEC", 97), "마미": (403, "KEC", 10),
    "김세빈": (404, "KEC", 11), "김세인": (405, "KEC", 18), "박정아": (406, "KEC", 9),
    "김다은": (407, "KEC", 3), "유다은": (408, "KEC", 14), "김현지": (409, "KEC", 17),
    "문정원": (410, "KEC", 12), "이윤정": (411, "KEC", 6), "손혜진": (412, "KEC", 7),
}


def classify_action(line: str) -> Tuple[str, bool]:
    if "서브" in line:
        return "serve", ("성공" in line or "에이스" in line)
    if "리시브" in line:
        return "receive", ("정확" in line or ("실패" not in line and "아" not in line))
    if "세트" in line:
        return "set", ("정확" in line or ("실패" not in line and "오버넷" not in line))
    if "디그" in line:
        return "dig", ("실패" not in line and "라인오버" not in line and "기타범실" not in line)
    if "블록킹" in line or "블로킹" in line:
        return "block", ("성공" in line or "유효" in line or "어시스트" in line)
    return "attack", ("성공" in line)


def parse_rallies() -> List[Dict[str, Any]]:
    raw_path = ROOT / "data" / "raw_1129_sets123.txt"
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

        prev_soop, prev_kec = 0, 0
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
            scorer = last_ev["t"] if last_ev["ok"] else ("KEC" if last_ev["t"] == "SOOP" else "SOOP")
            if scorer == "SOOP":
                prev_soop += 1
            else:
                prev_kec += 1
            if len(scores) >= 2:
                if scorer == "SOOP":
                    prev_soop = max(prev_soop, scores[0])
                else:
                    prev_kec = max(prev_kec, scores[-1])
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
                "score_soop": prev_soop,
                "score_kec": prev_kec,
                "score_home": prev_soop,
                "score_away": prev_kec,
                "score": {"SOOP": prev_soop, "KEC": prev_kec},
                "landing": [85, 25] if scorer == "SOOP" else [15, 25],
                "events": events,
            })
            rid += 1
    return rallies


def build_scenarios(rallies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """박은서 선수 득점 랠리만 시뮬레이션 시나리오로 생성한다."""
    scenarios: List[Dict[str, Any]] = []
    sid = 1
    for r in rallies:
        last_ev = r["events"][-1]
        if not (r["scorer"] == "SOOP" and last_ev["n"] == "박은서" and last_ev["ok"]):
            continue
        set_no = r["set_no"]
        action_txt = last_ev["a"]
        sh, sa = r["score_home"], r["score_away"]
        scenarios.append({
            "id": sid,
            "set_no": set_no,
            "code": f"SET{set_no}_PES_{sid}",
            "title": f"🔥 [{set_no}세트 박은서] {action_txt} ({sh}:{sa})",
            "subtitle": f"{set_no}세트 {sh}:{sa} | " + " → ".join(f"{e['n']} {e['a']}" for e in r["events"][-3:]),
            "attack_team": "SOOP",
            "sort_order": sid - 1,
            "phases": [
                {
                    "name": "수비 & 세트 연결",
                    "dur": 1200,
                    "moves": [
                        {"who": "atk.S", "to": [25, 48], "delay": 0, "end": 0.45},
                        {"who": "atk.OH1", "to": [75, 22], "delay": 0.1, "end": 0.85, "trail": True},
                        {"who": "def.MB1", "to": [18, 45], "delay": 0.2, "end": 0.9},
                    ],
                    "ball": [
                        {"from": ["def", 80, 25], "to": ["atk", 25, 48], "h": 22, "delay": 0, "end": 0.48},
                        {"from": ["atk", 25, 48], "to": ["atk", 80, 55], "h": 20, "delay": 0.5, "end": 1.0},
                    ],
                    "focus": "atk.S",
                    "tags": [f"#{set_no}세트", "#박은서득점", f"#{sh}대{sa}"],
                    "text": f"{set_no}세트 {sh}:{sa} 상황에서 수비 후 박은서에게 공격/블로킹 찬스가 연결됩니다.",
                },
                {
                    "name": action_txt,
                    "dur": 1200,
                    "moves": [
                        {"who": "atk.OH1", "to": [86, 30], "delay": 0, "end": 0.4, "trail": True},
                        {"who": "def.OH2", "to": [72, 62], "delay": 0.2, "end": 0.8},
                    ],
                    "ball": [
                        {"from": ["atk", 80, 55], "to": ["def", 20, 35], "h": 14, "delay": 0, "end": 0.9},
                    ],
                    "focus": "atk.OH1",
                    "tags": [f"#{set_no}세트", "#박은서"],
                    "text": f"{action_txt}! 박은서 득점 성공 ({sh}:{sa})",
                },
            ],
        })
        sid += 1
    return scenarios


def main() -> None:
    players: List[Dict[str, Any]] = [
        # SOOP (홈, SOOP)
        build_player(801, "SOOP", "이즈쉬에", "MB", 11, 3, 14, (10, 15), 66.67, 12.71, (1, 15), (3, 10), (7, 7), (0, 0), (1, 4), 2),
        build_player(802, "SOOP", "박은서", "OH", 7, 3, 12, (11, 24), 45.83, 20.34, (0, 15), (1, 7), (9, 11), (0, 8), (1, 6), 2),
        build_player(803, "SOOP", "오드리아나", "OP", 1, 3, 12, (10, 37), 27.03, 31.36, (1, 11), (1, 6), (7, 10), (0, 3), (0, 2), 2),
        build_player(804, "SOOP", "고의정", "OH", 10, 2, 8, (8, 13), 61.54, 11.02, (0, 5), (0, 3), (8, 10), (3, 8), (1, 3), 1),
        build_player(805, "SOOP", "하혜진", "MB", 14, 3, 7, (3, 12), 25.0, 10.17, (0, 6), (4, 14), (11, 12), (0, 2), (1, 2), 0),
        build_player(806, "SOOP", "고예림", "OH", 17, 3, 2, (1, 15), 6.67, 12.71, (1, 6), (0, 2), (3, 3), (4, 15), (0, 0), 2),
        build_player(807, "SOOP", "박수빈", "S", 3, 3, 2, (1, 2), 50.0, 1.69, (0, 11), (1, 12), (10, 11), (0, 0), (32, 87), 3),
        build_player(808, "SOOP", "유가람", "OH", 8, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (3, 4), (0, 2), (0, 1), 0),
        build_player(809, "SOOP", "전하리", "OH", 19, 3, 0, (0, 0), None, None, (0, 4), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(810, "SOOP", "한다혜", "L", 5, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (18, 21), (9, 21), (3, 10), 0),
        build_player(811, "SOOP", "임주은", "MB", 15, 1, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(812, "SOOP", "김미주", "S", 2, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(813, "SOOP", "김서영", "MB", 4, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(814, "SOOP", "김주솔", "S", 6, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(815, "SOOP", "박연화", "OP", 9, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(816, "SOOP", "서지혜", "OH", 12, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(817, "SOOP", "송은채", "L", 13, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(818, "SOOP", "이원정", "S", 16, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(819, "SOOP", "이혜수", "OH", 18, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(820, "SOOP", "전새얀", "OH", 20, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),

        # 한국도로공사 (어웨이, KEC)
        build_player(401, "KEC", "모마", "OP", 9, 3, 19, (14, 41), 34.15, 35.96, (5, 18), (0, 1), (8, 13), (0, 0), (2, 5), 5),
        build_player(402, "KEC", "강소휘", "OH", 97, 3, 14, (13, 27), 48.15, 23.68, (0, 14), (1, 8), (11, 14), (8, 21), (2, 5), 3),
        build_player(403, "KEC", "마미", "OH", 23, 3, 7, (6, 12), 50.0, 10.53, (1, 5), (0, 3), (6, 7), (11, 25), (0, 0), 1),
        build_player(404, "KEC", "김세빈", "MB", 33, 3, 6, (2, 7), 28.57, 6.14, (0, 6), (4, 19), (6, 6), (0, 1), (2, 4), 1),
        build_player(405, "KEC", "김세인", "OH", 15, 2, 4, (4, 9), 44.44, 7.89, (0, 2), (0, 1), (1, 1), (1, 4), (0, 1), 1),
        build_player(406, "KEC", "박정아", "OH", 7, 2, 2, (2, 11), 18.18, 9.65, (0, 4), (0, 2), (4, 4), (1, 2), (0, 0), 1),
        build_player(407, "KEC", "김다은", "S", 12, 2, 1, (1, 2), 50.0, 1.75, (0, 2), (0, 5), (1, 1), (0, 0), (17, 43), 2),
        build_player(408, "KEC", "유다은", "MB", 14, 1, 1, (0, 1), None, 0.88, (0, 4), (1, 4), (1, 1), (0, 0), (0, 0), 2),
        build_player(409, "KEC", "김현지", "MB", 17, 3, 0, (0, 3), None, 2.63, (0, 6), (0, 13), (3, 5), (1, 4), (0, 0), 0),
        build_player(410, "KEC", "문정원", "L", 8, 3, 0, (0, 0), None, None, (0, 0), (0, 0), (19, 21), (4, 10), (2, 6), 1),
        build_player(411, "KEC", "이윤정", "S", 1, 3, 0, (0, 1), None, 0.88, (0, 5), (0, 3), (4, 5), (0, 0), (15, 52), 1),
        build_player(412, "KEC", "손혜진", "S", 5, 2, 0, (0, 0), None, None, (0, 2), (0, 0), (1, 1), (0, 0), (0, 2), 0),
        build_player(413, "KEC", "김현아", "MB", 18, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(414, "KEC", "나민지", "L", 2, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(415, "KEC", "박윤서", "OH", 11, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(416, "KEC", "오은채", "MB", 16, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
        build_player(417, "KEC", "이수연", "S", 19, 0, 0, (0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0),
    ]

    rallies = parse_rallies()
    data = {
        "match_info": {
            "date": "2024-11-29",
            "alt_date": "2026-11-29",
            "day": "금",
            "time": "16:00",
            "league": "2024-2025 V-리그 여자부 2R",
            "venue": "숲 스타디움",
            "title": "[SOOP vs 한국도로공사] V-리그 전술 분석 & 리뷰 판",
            "home_team": "SOOP",
            "away_team": "KEC",
            "result_text": "SOOP 3 : 0 한국도로공사 (총득점 75 : 66)",
            "set_scores": "25:22, 25:22, 25:22",
            "total_score": "75 : 66",
        },
        "teams": [
            {
                "id": "SOOP",
                "name": "SOOP",
                "short_name": "SOOP",
                "primary_color": "#0066FF",
                "accent_color": "#60A5FA",
                "bg_color": "#0F1E36",
                "is_home": 1,
            },
            {
                "id": "KEC",
                "name": "한국도로공사 하이패스",
                "short_name": "한국도로공사",
                "primary_color": "#0B4EA2",
                "accent_color": "#4FD1C5",
                "bg_color": "#112238",
                "is_home": 0,
            },
        ],
        "players": players,
        "sets": [
            {"set_no": 1, "soop_score": 25, "kec_score": 22, "winner": "SOOP", "score_home": 25, "score_away": 22},
            {"set_no": 2, "soop_score": 25, "kec_score": 22, "winner": "SOOP", "score_home": 25, "score_away": 22},
            {"set_no": 3, "soop_score": 25, "kec_score": 22, "winner": "SOOP", "score_home": 25, "score_away": 22},
        ],
        "lineups": {
            "SOOP": {"S": 807, "OH1": 802, "OH2": 806, "OP": 803, "MB1": 801, "MB2": 805, "L": 810},
            "KEC": {"S": 411, "OH1": 402, "OH2": 403, "OP": 401, "MB1": 404, "MB2": 409, "L": 410},
        },
        "set_lineups": {},
        "summary": {
            "SOOP": {
                "attack_pct": 37.3,
                "attack_pts": 44,
                "block_pts": 10,
                "serve_pts": 3,
                "opp_errors": 18,
                "dig_made": 76,
                "receive_made": 16,
                "set_made": 39,
                "errors": 12,
                "total_pts": 75,
            },
            "KEC": {
                "attack_pct": 36.8,
                "attack_pts": 42,
                "block_pts": 6,
                "serve_pts": 6,
                "opp_errors": 12,
                "dig_made": 65,
                "receive_made": 26,
                "set_made": 40,
                "errors": 18,
                "total_pts": 66,
            },
        },
        "key_players": {
            "SOOP": {
                "points": {"name": "이즈쉬에", "value": 14},
                "attack": {"name": "박은서", "value": 11},
                "serve": {"name": "고예림", "value": 1},
                "block": {"name": "하혜진", "value": 4},
                "dig": {"name": "한다혜", "value": 18},
                "receive": {"name": "한다혜", "value": 9},
                "set": {"name": "박수빈", "value": 32},
            },
            "KEC": {
                "points": {"name": "모마", "value": 19},
                "attack": {"name": "모마", "value": 14},
                "serve": {"name": "모마", "value": 5},
                "block": {"name": "김세빈", "value": 4},
                "dig": {"name": "문정원", "value": 19},
                "receive": {"name": "마미", "value": 11},
                "set": {"name": "김다은", "value": 17},
            },
        },
        "best_players": {
            "SOOP": [
                {"rank": 1, "name": "고예림", "votes": 274, "pct": 43},
                {"rank": 2, "name": "박은서", "votes": 166, "pct": 26},
                {"rank": 3, "name": "이즈쉬에", "votes": 116, "pct": 18},
            ],
            "KEC": [
                {"rank": 1, "name": "강소휘", "votes": 129, "pct": 50},
                {"rank": 2, "name": "문정원", "votes": 39, "pct": 15},
                {"rank": 3, "name": "박정아", "votes": 32, "pct": 12},
            ],
        },
        "set_stats": [],
        "rallies": rallies,
        "scenarios": build_scenarios(rallies),
    }

    out_path = ROOT / "js" / "data_1129.js"
    js_content = (
        "// 11월 29일 SOOP(홈) vs 한국도로공사(어웨이) 전술 분석 데이터\n"
        "window.BOOTSTRAP_1129 = "
        + json.dumps(data, ensure_ascii=False, indent=2)
        + ";\n"
        "window.MATCHES = window.MATCHES || {};\n"
        "window.MATCHES['2024-11-29'] = window.BOOTSTRAP_1129;\n"
        "window.MATCHES['2026-11-29'] = window.BOOTSTRAP_1129;\n"
    )
    out_path.write_text(js_content, encoding="utf-8")
    print(f"Generated {out_path} ({len(players)} players)")


if __name__ == "__main__":
    main()
