#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — TLS 초기화·Ready=False 증상에서 Secret 소유 충돌(1, focal), Issuer Ready 상태(2), CertificateRequest 승인(3), 서명·갱신 결과(4)를 차례로 분기해 조치하는 진단 순서도.
"""cert-manager 소유권 충돌 및 장애 진단 순서도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 748
SX = 232  # Spine center X
DX, DY = 160, 40  # Diamond half-width & half-height
AX, AW, AH = 504, 436, 68  # Right action box x, w, h (right=940 <= 960)
LEGEND_Y = 696
assert H - (LEGEND_Y + 24) >= 24

d = D(
    W,
    H,
    "CERT-MANAGER · CONFLICT & DIAGNOSTIC FLOWCHART",
    "소유권 충돌과 발급 장애 진단 순서도",
    "TLS 인증서 초기화 반복이나 Certificate Ready=False 증상에서 Secret 소유권 충돌, Issuer 준비 상태, CertificateRequest 승인, 서명·갱신 오류를 순서대로 분기해 진단하고 조치하는 흐름.",
    lead=None,
)
d.t(
    12,
    74,
    "Secret 소유권 충돌을 가장 먼저 가른 뒤 Issuer → CertificateRequest 승인 → 서명·Order 순으로 원인을 좁힌다",
    13,
    MUTED,
    KR,
    "start",
)

# Vertical geometry (stride = 114px between diamond centers, vertical connectors = 34px)
START_Y, START_H = 104, 40  # bottom = 144
D_YS = [220, 336, 452, 568]  # top=y-40, bot=y+40 (gaps: 144->180=36, 260->296=36, 376->412=36, 492->528=36)
END_Y, END_H = 644, 40  # 608->644=36


def draw_oval(cx, y, w, h, col, label):
    x = cx - w // 2
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" '
        f'fill="{col}16" stroke="{col}" stroke-width="1.3"/>'
    )
    d.t(cx, y + h // 2 + 5, label, 13, col, KR, "middle", 600)


def draw_diamond(cx, cy, col, l1, l2, focal=False):
    pts = f"{cx},{cy - DY} {cx + DX},{cy} {cx},{cy + DY} {cx - DX},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{PAPER}" stroke="none"/>'
    )
    d.o.append(
        f'<polygon points="{pts}" fill="{col}{"1C" if focal else "12"}" '
        f'stroke="{col}" stroke-width="{"1.6" if focal else "1.2"}"/>'
    )
    d.t(cx, cy - 3, l1, 13, col, KR, "middle", 600)
    f2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
    d.t(cx, cy + 16, l2, 11.5 if f2 == MONO else 12, MUTED, f2, "middle")


def draw_action(y_center, col, l1, l2):
    y = y_center - AH // 2
    cx = AX + AW // 2
    d.tone(AX, y, AW, AH, col, r=6, op="12", sw=1.2)
    d.t(cx, y + 25, l1, 13, col, KR, "middle", 600)
    f2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
    d.t(cx, y + 48, l2, 13 if f2 == KR else 12, INK, f2, "middle")


# 1) Arrows first (vertical 36px, horizontal 118px -> 36*4=144 >= 118 -> no short advice!)
# Start -> D1
d.arrow([(SX, START_Y + START_H), (SX, D_YS[0] - DY - 2)], INFO, "info", 1.5)

# Spine D1 -> D2 -> D3 -> D4 -> End
spine_branches = [
    (D_YS[0], D_YS[1], INFO, "info", "아니오"),
    (D_YS[1], D_YS[2], OK, "ok", "예"),
    (D_YS[2], D_YS[3], OK, "ok", "예"),
]
for y_from, y_to, col, mk, lab in spine_branches:
    d.arrow([(SX, y_from + DY), (SX, y_to - DY - 2)], col, mk, 1.5)
    d.t(SX + 12, (y_from + DY + y_to - DY) // 2 + 4, lab, 13, col, KR, "start", 600)

# D4 -> End
d.arrow([(SX, D_YS[3] + DY), (SX, END_Y - 2)], OK, "ok", 1.5)
d.t(SX + 12, (D_YS[3] + DY + END_Y) // 2 + 4, "정상", 13, OK, KR, "start", 600)

# Horizontal right branches from D1..D4 to Actions
right_branches = [
    (D_YS[0], BAD, "bad", "예"),
    (D_YS[1], WARN, "warn", "아니오"),
    (D_YS[2], WARN, "warn", "아니오"),
    (D_YS[3], BAD, "bad", "실패"),
]
for cy, col, mk, lab in right_branches:
    d.arrow([(SX + DX, cy), (AX - 2, cy)], col, mk, 1.5)
    d.t((SX + DX + AX) // 2, cy - 10, lab, 13, col, KR, "middle", 600)

# 2) Shapes on top of arrows
draw_oval(SX, START_Y, 316, START_H, INFO, "시작: TLS 초기화 · Ready=False")

draw_diamond(SX, D_YS[0], ACC, "1 Secret 소유 충돌?", "GitOps · Helm · shim", focal=True)
draw_diamond(SX, D_YS[1], INFO, "2 Issuer Ready=True?", "describe issuer")
draw_diamond(SX, D_YS[2], INFO, "3 CR Approved=True?", "describe cr")
draw_diamond(SX, D_YS[3], INFO, "4 서명 · 갱신 정상?", "cmctl status")

draw_action(D_YS[0], BAD, "소유권 단일화 (Git은 Certificate만 선언)", "selfHeal Secret 제거 · 중복 shim 어노테이션 삭제")
draw_action(D_YS[1], WARN, "CA Secret · Webhook · cainjector 점검", "IsCA · Secret 존재 · cluster-resource-ns · cmctl check api")
draw_action(D_YS[2], WARN, "Approver 정책 확인 또는 수동 승인", "approver-policy 조건 점검 · cmctl approve 실행")
draw_action(D_YS[3], BAD, "CR · Order · Challenge 원인 수정 후 재발급", "SigningError(CA 키 짝) · CA 만료 · ACME 실패 해소 뒤 cmctl renew")

draw_oval(SX, END_Y, 328, END_H, OK, "정상: Secret 반영 · 3중 메트릭 감시")

# 3) Legend (13px KR · all 5 tokens used: ACC + 4 status colors)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("핵심 분기", ACC),
    ("진단 단계", INFO),
    ("설정 · 승인 점검", WARN),
    ("충돌 · 실패 조치", BAD),
    ("정상 통과", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 42 + int(sum(13 if "가" <= ch <= "힣" else 8 for ch in lab))

out = os.path.join(ASSETS, "01-03.conflict-and-debug-flowchart.svg")
d.save(out)
print("wrote", out, W, H)
