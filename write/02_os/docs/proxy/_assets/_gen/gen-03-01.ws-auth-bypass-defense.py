#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""03-01 WebSocket 헤더 기반 무토큰 인증 우회 대 3단 방어(Paired policy-evaluation traces).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 852
LEG_Y = 804
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 03-01 · FLOWCHART",
    "Upgrade 헤더 인증 우회 대 3단 방어 평가 흐름",
    "좌측 취약 분기(A0–A4)는 POST /api/admin/users 요청에 위조 Upgrade: websocket 헤더만 붙여 ext_authz 를 "
    "건너뛰고 백엔드 일반 REST 로 실행되는 무토큰 우회 사고를 보인다. 우측 3단 방어 분기(B0–B4)는 "
    "1차 HTTPS 요청(B0 POST /api/ws-ticket)에서 ext_authz 통과 뒤 30초 티켓을 발급받고, 별도 2차 요청(B1)이 "
    "프록시 관문 1(전용 /ws/ 라우트 분리 — /api/ 는 일반 ext_authz 유지 및 upgrade 꺼짐으로 무토큰 401/403 차단), "
    "앱 관문 2(Origin 허용 목록 정확 일치), 앱·Redis 관문 3(일회성 티켓 GETDEL 원자적 소비)을 모두 통과해야 "
    "101 전환을 허용하는 흐름을 보인다.",
    lead="Upgrade 헤더 존재만으로 인증을 건너뛰면 일반 REST 가 열리고, 경로·Origin·1회 티켓 3단 관문으로 우회를 차단합니다.",
)


def zone_box(x, y, w, h, title, stroke=RULE):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{stroke}" stroke-width="1" stroke-dasharray="4 3"/>'
    )
    d.t(x + 14, y + 20, title, 13, MUTED, KR, "start", 600)


def oval(x, y, w, h, line1, line2=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2 is None:
        sz = 13 if is_kr(line1) else 12
        d.t(x + w / 2, y + h / 2 + 5, line1, sz, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        sz1 = 13 if is_kr(line1) else 12
        sz2 = 13 if is_kr(line2) else 11
        d.t(x + w / 2, y + 21, line1, sz1, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 40, line2, sz2, MUTED, KR if is_kr(line2) else MONO, "middle")


def step(x, y, w, h, line1, line2=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2 is None:
        sz = 13 if is_kr(line1) else 12
        d.t(x + w / 2, y + h / 2 + 5, line1, sz, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        sz1 = 13 if is_kr(line1) else 12
        sz2 = 13 if is_kr(line2) else 11
        d.t(x + w / 2, y + 22, line1, sz1, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 42, line2, sz2, MUTED, KR if is_kr(line2) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2 is None:
        sz = 13 if is_kr(line1) else 12
        d.t(cx, cy + 5, line1, sz, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        sz1 = 13 if is_kr(line1) else 12
        sz2 = 13 if is_kr(line2) else 11
        d.t(cx, cy - 3, line1, sz1, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 16, line2, sz2, MUTED, KR if is_kr(line2) else MONO, "middle")


# Paired zones (4px grid)
# Left zone (Trace A: vulnerable header bypass): x=20..324 (w=304), spine AX=172
# Right zone (Trace B: 3-layer defense): x=344..940 (w=596), spine BX=516, reject RX=736..924 (w=188)
zone_box(20, 92, 304, 692, "A. 취약 분기 · 헤더 우회", stroke=f"{BAD}55")
zone_box(344, 92, 596, 692, "B. 3단 방어 · 경로·Origin·티켓", stroke=f"{OK}55")

AX = 172
BX = 516
HW, HH = 128, 40
RX, RW = 736, 188
RMX = (BX + HW + RX) // 2  # (644 + 736) // 2 = 690

# Subtle split layer boundary inside Zone B separating Proxy (Gate 1) vs App/Redis (Gate 2-3)
d.line(356, 416, 496, 416, RULE, 1.0, "4 3")
d.line(644, 416, 928, 416, RULE, 1.0, "4 3")
d.t(924, 404, "↑ 프록시", 13, MUTED, KR, "end", 600)
d.t(924, 436, "↓ 앱 · Redis", 13, MUTED, KR, "end", 600)

# --- 1. Connectors (strictly vertical or horizontal) ---
# Trace A vertical spine (all BAD: security bypass incident)
d.arrow([(AX, 172), (AX, 260)], BAD, "bad", 1.5)
d.arrow([(AX, 340), (AX, 428)], BAD, "bad", 1.5)
d.arrow([(AX, 484), (AX, 568)], BAD, "bad", 1.5)
d.arrow([(AX, 624), (AX, 716)], BAD, "bad", 1.5)

# Trace B vertical spine (dashed between B0 1st request and B1 separate 2nd request)
d.arrow([(BX, 172), (BX, 220)], INFO, "info", 1.5, dash="4 3")
d.arrow([(BX, 268), (BX, 312)], INFO, "info", 1.5)
d.arrow([(BX, 392), (BX, 440)], OK, "ok", 1.5)
d.arrow([(BX, 520), (BX, 580)], OK, "ok", 1.5)
d.arrow([(BX, 660), (BX, 716)], OK, "ok", 1.6)

# Trace B right defensive exits (WARN: normal policy / defensive block, separated from BAD incident)
d.arrow([(BX + HW, 352), (RX, 352)], WARN, "warn", 1.5, dash="5 3")
d.arrow([(BX + HW, 480), (RX, 480)], WARN, "warn", 1.5, dash="5 3")
d.arrow([(BX + HW, 620), (RX, 620)], WARN, "warn", 1.5, dash="5 3")

# --- 2. Trace A shapes (vulnerable header-only bypass — BAD) ---
oval(36, 124, 272, 48, "A0 POST /api/admin/users", "가짜 Upgrade: websocket", c=BAD, fill=f"{BAD}10", sw=1.2, title_c=BAD)
diamond(AX, 300, 124, HH, "Upgrade 헤더 존재?", "경로 무시 · 헤더만 검사", c=BAD, fill=PAPER2, sw=1.3, title_c=BAD)
step(40, 428, 264, 56, "ext_authz SKIPPED", "앞단 인증 필터 우회", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)
step(40, 568, 264, 56, "백엔드 일반 REST 실행", "Upgrade 헤더 무시", c=BAD, fill=f"{BAD}18", sw=1.3, title_c=BAD)
oval(40, 716, 264, 48, "200 OK · 무토큰 우회", "Origin·티켓 미도달", c=BAD, fill=f"{BAD}22", sw=1.5, title_c=BAD)

# --- 3. Trace B shapes (3-layer defense) ---
oval(364, 124, 304, 48, "B0 POST /api/ws-ticket", "1차 HTTPS · ext_authz → 30s 발급", c=INFO, fill=PAPER2, sw=1.2, title_c=INFO)
oval(364, 220, 304, 48, "B1 업그레이드 요청 진입", "GET /ws/chat?ticket=… (vs /api/)", c=INFO, fill=PAPER2, sw=1.2, title_c=INFO)
diamond(BX, 352, HW, HH, "관문 1: 전용 /ws/?", "프록시 · 라우트 분리", c=INFO, fill=PAPER2, sw=1.2, title_c=INK)
diamond(BX, 480, HW, HH, "관문 2: Origin 일치?", "앱 · 허용 목록", c=INFO, fill=PAPER2, sw=1.2, title_c=INK)
# Focal 1: Gate 3 one-time ticket atomic consume
diamond(BX, 620, HW, HH, "관문 3: 1회 티켓?", "앱 · Redis GETDEL", c=ACC, fill=f"{ACC}14", sw=1.6, title_c=ACC)
oval(376, 716, 280, 48, "101 Switching Protocols", "인증된 WS 터널", c=OK, fill=f"{OK}18", sw=1.4, title_c=OK)

# Defensive policy / reject boxes (WARN — distinct from BAD breach!)
step(RX, 324, RW, 56, "/api/ 일반 인증 유지", "upgrade 꺼짐 · 401/403", c=WARN, fill=f"{WARN}14", sw=1.2, title_c=WARN)
oval(RX, 456, RW, 48, "403 Forbidden", "CSWSH 차단", c=WARN, fill=f"{WARN}14", sw=1.2, title_c=WARN)
oval(RX, 596, RW, 48, "401 / 403", "만료·재사용 차단", c=WARN, fill=f"{WARN}14", sw=1.2, title_c=WARN)

# --- 4. Connector labels ---
d.t(AX + 12, 220, "A1 무토큰", 13, BAD, KR, "start", 600)
d.t(AX + 12, 388, "A2 예 · 첫 분기", 13, BAD, KR, "start", 600)
d.t(AX + 12, 530, "A3 검증 생략", 13, BAD, KR, "start", 600)
d.t(AX + 12, 674, "A4 우회 도달", 13, BAD, KR, "start", 600)

d.t(BX + 12, 200, "별도 2차 요청 · 티켓 지참", 13, INFO, KR, "start", 600)
d.t(BX + 12, 420, "B2 예 (/ws/)", 13, OK, KR, "start", 600)
d.t(BX + 12, 554, "B3 PASS", 11, OK, MONO, "start", 600)
d.t(BX + 12, 692, "B4 PASS · 1회 소진", 13, OK, KR, "start", 600)

d.t(RMX, 340, "아니오", 13, WARN, KR, "middle", 600)
d.t(RMX, 468, "불일치", 13, WARN, KR, "middle", 600)
d.t(RMX, 608, "무효·중복", 13, WARN, KR, "middle", 600)

# --- 5. Legend (breach BAD vs defensive block WARN cleanly separated; no internal jargon) ---
d.legend(
    LEG_Y,
    [
        ("발급·관문", INFO),
        ("1회 티켓", ACC),
        ("통과·101", OK),
        ("정책·차단", WARN),
        ("우회 사고", BAD),
    ],
)

out_path = ASSETS / "03-01.ws-auth-bypass-defense.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
