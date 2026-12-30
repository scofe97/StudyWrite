#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""관측 질문·장애 신호 5종 × 수집 원천 4종(Source/Destination Envoy, Ambient, Actuator) 가시성·맹점 매트릭스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (모든 상수 4의 배수, W=920, 12px/920=1.304%)
left_pad = 12
right_pad = 16
comp_col_w = 180
comp_role_gap = 12
role_col_w = 166
role_col_gap = 12
header_h = 52
row_h = 56
row_stride = 64

roles = [
    ("Source Envoy", "source 측"),
    ("Destination Envoy", "destination 측"),
    ("Ambient 프록시", "ztunnel·waypoint"),
    ("Spring Actuator", "Micrometer 내부"),
]

components = [
    ("연결 거부·차단·지연", "503 UF·UO / 504 UT"),
    ("서비스 간 RED·mTLS", "요청·지연·암호화"),
    ("JVM Heap·GC·스레드", "Pause · Blocked"),
    ("HikariCP DB 풀 고갈", "pending · timeout"),
    ("비즈니스 도메인 지표", "주문·결제 실패"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad"
grid = [
    [
        ("우선 포착", "UF·UO·UT 503·504", "focal"),
        ("부분 관측", "발신 UF·UO 미도달", "warn"),
        ("계층 분리", "ztunnel L4 · waypoint", "warn"),
        ("미진입·불일치", "UF·UO 0 · 앱 200 가능", "bad"),
    ],
    [
        ("RED만 관측", "mTLS unknown", "warn"),
        ("RED·mTLS 완전", "mutual_tls 검증", "ok"),
        ("계층 분리", "ztunnel mTLS·waypoint", "warn"),
        ("단독 HTTP만", "mTLS·피어 없음", "warn"),
    ],
    [
        ("맹점", "지연 상승만", "bad"),
        ("맹점", "JVM 불가시", "bad"),
        ("맹점", "네트워크 경계만", "bad"),
        ("직접 관측", "jvm_gc_pause_seconds_*", "ok"),
    ],
    [
        ("맹점", "지연만 노출", "bad"),
        ("맹점", "DB 풀 불가시", "bad"),
        ("맹점", "ztunnel TCP만", "bad"),
        ("직접 관측", "pending · active", "ok"),
    ],
    [
        ("맹점", "HTTP 코드만", "bad"),
        ("맹점", "사유 미해석", "bad"),
        ("맹점", "도메인 없음", "bad"),
        ("직접 관측", "커스텀 Counter·Timer", "ok"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "VISIBILITY MATRIX · ENVOY L7 VS SPRING BOOT ACTUATOR",
    "수집 원천별 관측 가시성과 상호 맹점 매트릭스",
    "연결 거부·차단·지연(503 UF·UO, 504 UT), 서비스 간 RED·mTLS, JVM Heap·GC·스레드, HikariCP DB 풀 고갈, 비즈니스 도메인 지표 5개 장애 신호를 "
    "Source Envoy, Destination Envoy, Ambient 프록시(ztunnel·waypoint), Spring Boot Actuator 4개 수집 원천과 교차한 가시성·맹점 매트릭스. "
    "UF·UO 는 수신·앱 진입 전 발신 측에서 차단되고 UT 는 앱 처리 중에도 발신 타임아웃이 먼저 만료돼 Source Envoy 가 우선 포착한다. "
    "Ambient 에서 DB 풀 TCP 는 ztunnel L4 TCP 만 보이며, JVM·HikariCP·비즈니스 지표는 Actuator 가 직접 관측한다.",
    lead="연결 실패(UF)·서킷 차단(UO)·타임아웃(UT)은 Source Envoy 가 우선 포착하고 JVM·DB 풀·도메인은 Actuator 가 맡습니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "관측 질문 · 장애 신호", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "핵심 5개 축", 12, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in txt)


def pick_font(txt):
    return KR if has_kr(txt) else MONO


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13 if has_kr(rname) else 12, INK, pick_font(rname), weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12 if has_kr(rsub) else 11, MUTED, pick_font(rsub))

STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
}

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 10, ry + 23, cname, 12, INK, KR, anchor="start", weight=600)
    d.t(left_pad + 10, ry + 43, hint, 12 if has_kr(hint) else 11, MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        s1 = 12 if has_kr(line1) else 11
        s2 = 12 if has_kr(line2) else 11
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="18", sw=1.4)
            d.t(cx_mid, ry + 23, line1, s1, ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 23, line1, s1, c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("발신 우선 포착", ACC),
        ("직접 관측", OK),
        ("부분 · 조건부", WARN),
        ("맹점 · 불일치", BAD),
    ],
)

out = ASSETS / "06-01.envoy-vs-actuator-metrics-matrix.svg"
d.save(str(out))
print("wrote", out.name)
