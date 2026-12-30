#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""운영 클러스터 리소스 전수 감사 판정 흐름도 (SA 레거시 토큰·과권한 RBAC·NetworkPolicy 사각지대 병렬 전수 검사).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 720
assert W % 4 == 0 and H % 4 == 0


class FlowDoc(D):
    """폭 960 기준 한글 13px(1.35%) 이상을 유지하고 다이아몬드 분기 노드를 그린다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def diamond(self, cx, cy, dw, dh, fill, stroke, sw=1.2):
        pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
        self.o.append(
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 34 + round(tw)


d = FlowDoc(
    W,
    H,
    "FLOWCHART · K8S AUDIT RESOURCE TRIAGE",
    "운영 클러스터 리소스 전수 감사 판정 흐름",
    "읽기 전용으로 추출한 Secret·RBAC·CSR·Namespace·Pod·NetworkPolicy 리소스 JSON에서 "
    "4개 검사(레거시 SA 토큰, 과권한 RBAC·CSR, NS 기본 차단 누락, Egress 누락)를 병렬 갈래로 전수 실행해 "
    "모든 검출 결과를 합산한 뒤 정상 통제와 조치 대상 확정으로 가르는 흐름도다.",
    lead="서비스 영향 0(읽기 전용)으로 추출한 리소스 JSON에서 4개 검사를 병렬 전수 실행해 결과를 합산합니다",
)

# 결정론적 좌표 (모두 4px 배수, 4개 병렬 열이 X_MID=464 기준 좌우 대칭)
XS = [116, 348, 580, 812]  # stride = 232, 각 열 중심
X_MID = 464                # (XS[0] + XS[3]) // 2
BW = 176                   # 리소스·검출 상자 폭 (half=88)
DW, DH = 88, 44            # 다이아몬드 반폭·반높이
PASS_DX = 120              # 다이아몬드 중심 -> 우측 정상 통과 우회선 x 간격 (32px 여백)

Y_START = 96               # 시작 타원 y (h=40 -> 96..136)
Y_FORK = 160               # 상단 병렬 분기 버스 y
Y_RES = 188                # 리소스 대상 상자 y (h=52 -> 188..240)
Y_DIA = 320                # 판정 다이아몬드 중심 y (276..364)
Y_FIND = 408               # 검출 상자 y (h=60 -> 408..468)
Y_JOIN = 496               # 열별 정상·검출 합류 y
Y_BUS = 524                # 하단 전수 결과 합류 버스 y
Y_FINAL = 600              # 최종 통합 판정 다이아몬드 중심 y (dh=40 -> 560..640)
FINAL_DW, FINAL_DH = 116, 40

BRANCHES = [
    {
        "x": XS[0],
        "res": "1 Secret",
        "field": "service-account-token",
        "q": "레거시 토큰?",
        "focal": False,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "col": BAD,
        "mk": "bad",
        "f1": "취약: 정적 토큰",
        "f2": "투사 전환 · 삭제",
    },
    {
        "x": XS[1],
        "res": "2 RBAC · CSR",
        "field": "Role · Binding · CSR",
        "q": "과권한·CSR 승인?",
        "focal": True,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "col": BAD,
        "mk": "bad",
        "f1": "취약: 과권한·비밀",
        "f2": "최소 권한 · CSR 통제",
    },
    {
        "x": XS[2],
        "res": "3 NS · Pod",
        "field": "podSelector: {}",
        "q": "기본 차단 누락?",
        "focal": False,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "col": BAD,
        "mk": "bad",
        "f1": "사각지대: 무방비",
        "f2": "미선택 추출 · 차단",
    },
    {
        "x": XS[3],
        "res": "4 NetPol",
        "field": "policyTypes: [Egress]",
        "q": "Egress 누락?",
        "focal": False,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "col": WARN,
        "mk": "warn",
        "f1": "반쪽 잠금: Egress",
        "f2": "DNS 53 + Egress 잠금",
    },
]

# ── 1. 직교 화살표·연결선 (z-order: 도형 뒤, 대각선 0 · 교차 0) ───────────────────
# 시작 -> 상단 병렬 분기 버스
d.line(X_MID, Y_START + 40, X_MID, Y_FORK, INFO, 1.4)
d.line(XS[0], Y_FORK, XS[3], Y_FORK, INFO, 1.4)
d.o.append(f'<circle cx="{X_MID}" cy="{Y_FORK}" r="4" fill="{INFO}"/>')

for b in BRANCHES:
    cx = b["x"]
    x_pass = cx + PASS_DX
    col = b["col"]
    mk = b["mk"]
    # 상단 분기 버스 -> 리소스 상자
    d.arrow([(cx, Y_FORK), (cx, Y_RES - 2)], INFO, "info", 1.4)
    # 리소스 상자 -> 판정 다이아몬드
    d.arrow([(cx, Y_RES + 52), (cx, Y_DIA - DH - 2)], INFO, "info", 1.4)
    # 다이아몬드(검출) -> 검출 상자
    d.arrow([(cx, Y_DIA + DH), (cx, Y_FIND - 2)], col, mk, 1.5)
    # 다이아몬드(정상) -> 우측 우회선 -> 열별 합류점
    d.path(f"M {cx + DW} {Y_DIA} L {x_pass} {Y_DIA} L {x_pass} {Y_JOIN} L {cx} {Y_JOIN}", OK, 1.3)
    # 검출 상자 -> 열별 합류점 -> 하단 전수 합류 버스
    d.line(cx, Y_FIND + 60, cx, Y_JOIN, col, 1.4)
    d.line(cx, Y_JOIN, cx, Y_BUS, INFO, 1.4)
    d.o.append(f'<circle cx="{cx}" cy="{Y_JOIN}" r="4" fill="{INFO}"/>')

# 하단 전수 결과 합류 버스 -> 최종 통합 판정 다이아몬드
d.line(XS[0], Y_BUS, XS[3], Y_BUS, INFO, 1.4)
for cx in XS[1:-1]:
    d.o.append(f'<circle cx="{cx}" cy="{Y_BUS}" r="4" fill="{INFO}"/>')
d.o.append(f'<circle cx="{X_MID}" cy="{Y_BUS}" r="4" fill="{INFO}"/>')
d.arrow([(X_MID, Y_BUS), (X_MID, Y_FINAL - FINAL_DH - 2)], INFO, "info", 1.5)

# 최종 판정 -> 좌측 정상 통제 / 우측 조치 대상 확정
X_OK_RIGHT = 284
X_BAD_LEFT = 644
d.arrow([(X_MID - FINAL_DW, Y_FINAL), (X_OK_RIGHT + 2, Y_FINAL)], OK, "ok", 1.5)
d.arrow([(X_MID + FINAL_DW, Y_FINAL), (X_BAD_LEFT - 2, Y_FINAL)], BAD, "bad", 1.5)

# ── 2. 시작·종료 타원 (rx=20) ────────────────────────────────────────────────
d.box(X_MID - 172, Y_START, 344, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(X_MID, Y_START + 25, "시작: 리소스 일괄 추출 (읽기 전용)", 13, INFO, KR, "middle", 600)

d.tone(44, Y_FINAL - 20, 240, 40, OK, r=20, op="14", sw=1.3)
d.t(164, Y_FINAL + 5, "정상 통제: 감사 통과", 13, OK, KR, "middle", 600)

d.tone(X_BAD_LEFT, Y_FINAL - 20, 280, 40, BAD, r=20, op="14", sw=1.3)
d.t(X_BAD_LEFT + 140, Y_FINAL + 5, "조치 대상 확정 (영향 분류)", 13, BAD, KR, "middle", 600)

# ── 3. 병렬 4개 갈래: 리소스 상자(rx=6) · 판정 다이아몬드 · 검출 상자(rx=6) ────────
for b in BRANCHES:
    cx = b["x"]
    col = b["col"]
    # 리소스 대상 상자
    d.box(cx - BW // 2, Y_RES, BW, 52, PAPER2, INFO, sw=1.2, r=6)
    d.t(cx, Y_RES + 22, b["res"], 13, INK, KR, "middle", 600)
    d.t(cx, Y_RES + 41, b["field"], 11, MUTED, MONO)

    # 판정 다이아몬드 (FOCAL 1곳: 2 RBAC · CSR, 나머지 조건 마름모는 모두 파란 판정 색 INFO 로 통일)
    if b["focal"]:
        d.diamond(cx, Y_DIA, DW, DH, f"{ACC}14", ACC, sw=1.6)
        d.t(cx, Y_DIA + 5, b["q"], 13, ACC, KR, "middle", 700)
    else:
        d.diamond(cx, Y_DIA, DW, DH, PAPER2, INFO, sw=1.2)
        d.t(cx, Y_DIA + 5, b["q"], 13, INK, KR, "middle", 600)

    # 검출 상자
    d.tone(cx - BW // 2, Y_FIND, BW, 60, col, r=6, op="12", sw=1.2)
    d.t(cx, Y_FIND + 24, b["f1"], 13, col, KR, "middle", 600)
    d.t(cx, Y_FIND + 46, b["f2"], 13, INK, KR)

    # 분기 라벨 (수직선은 오른쪽 start, 수평선은 위쪽 middle)
    d.t(cx + 10, Y_DIA + DH + 26, b["fail_lab"], 13, col, KR, "start", 600)
    d.t(cx + DW + 20, Y_DIA - 12, b["pass_lab"], 13, OK, KR, "middle", 600)

# 최종 통합 판정 다이아몬드
d.diamond(X_MID, Y_FINAL, FINAL_DW, FINAL_DH, PAPER2, INFO, sw=1.3)
d.t(X_MID, Y_FINAL + 5, "취약·사각지대 검출?", 13, INK, KR, "middle", 600)

d.t((X_OK_RIGHT + (X_MID - FINAL_DW)) // 2, Y_FINAL - 12, "아니오", 13, OK, KR, "middle", 600)
d.t(((X_MID + FINAL_DW) + X_BAD_LEFT) // 2, Y_FINAL - 12, "예", 13, BAD, KR, "middle", 600)

# ── 4. 범례 ──────────────────────────────────────────────────────────────────
LEG_Y = 672
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("권한 핵심 분기(초점)", ACC),
        ("병렬 점검·합류", INFO),
        ("정상 통과", OK),
        ("반쪽 잠금", WARN),
        ("취약·사각지대", BAD),
    ],
)

out = ASSETS / "05-04.netpol-rbac-blindspot-check.svg"
d.save(str(out))
print("wrote", out)
