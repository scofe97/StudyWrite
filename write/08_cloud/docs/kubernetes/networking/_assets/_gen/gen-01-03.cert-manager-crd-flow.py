#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — Certificate 선언(01)에서 임시 키 생성·CertificateRequest(02), Approver 승인(03), Private CA 직접 서명(04, focal) 대 ACME Order·Challenge 분기, issuing Secret 반영과 readiness 의 Ready=True 기록(05)까지 역할별 데이터 흐름.
"""cert-manager CRD 발급 흐름 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 652
LABEL_W = 96
N_STEPS = 5
SLOT_W = 170
RIGHT_PAD = 14
assert LABEL_W + N_STEPS * SLOT_W + RIGHT_PAD == W

HEADER_Y = 92
LANE_Y0 = 140
LANE_H = 112
N_LANES = 4
NW, NH = 148, 72
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 12  # 600
assert H - (LEGEND_Y + 24) >= 24

d = D(
    W,
    H,
    "CERT-MANAGER · CRD ISSUANCE DATA FLOW",
    "cert-manager CRD 발급 데이터 흐름",
    "Certificate 선언에서 keymanager 임시 개인키 생성, CertificateRequest 제출, Approver 승인, Private CA 직접 서명 대 ACME Order·Challenge 분기, issuing 컨트롤러의 Secret 원자 갱신과 readiness 컨트롤러의 Ready=True 기록까지의 역할별 흐름.",
    lead=None,
)
d.t(
    12,
    74,
    "Certificate 선언이 임시 키·CertificateRequest·승인을 거쳐 CA 직접 서명 또는 ACME 분기로 Secret 에 반영된다",
    13,
    MUTED,
    KR,
    "start",
)

STEPS = [
    ("01", "시작: 선언", False),
    ("02", "임시 키 · CSR", False),
    ("03", "승인", False),
    ("04", "서명 분기", True),
    ("05", "Secret 반영", False),
]

LANES = [
    ("API · CRD", "리소스"),
    ("CONTROLLER", "제어"),
    ("CA ISSUER", "사설 서명"),
    ("ACME 분기", "외부 검증"),
]


def step_cx(j):
    return LABEL_W + j * SLOT_W + SLOT_W // 2


def node_xy(j, k):
    x = step_cx(j) - NW // 2
    y = LANE_Y0 + k * LANE_H + (LANE_H - NH) // 2
    return x, y


def node_mid(j, k):
    x, y = node_xy(j, k)
    return x + NW // 2, y + NH // 2


# 1) 배경 레인 띠와 구분선 (z-order 최하단)
for k, (ln1, ln2) in enumerate(LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{ly}" width="{W - 24}" height="{LANE_H}" fill="{INK}06" stroke="none"/>'
        )
    d.line(12, ly, W - 12, ly, RULE, 0.8)
    cy = ly + LANE_H // 2
    f_ln1 = KR if any("가" <= ch <= "힣" for ch in ln1) else MONO
    s_ln1 = 13 if f_ln1 == KR else 11
    d.t(12 + (LABEL_W - 12) // 2, cy - 6, ln1, s_ln1, MUTED, f_ln1, "middle", 600)
    d.t(12 + (LABEL_W - 12) // 2, cy + 16, ln2, 13, SOFT, KR, "middle")
d.line(12, LANE_Y0 + N_LANES * LANE_H, W - 12, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 2) 상단 단계 헤더 칩 (01~05, 04 focal)
for j, (num, lab, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else INFO
    d.o.append(
        f'<rect x="{cx - 20}" y="{HEADER_Y}" width="40" height="18" rx="9" '
        f'fill="{col}24" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(cx, HEADER_Y + 13, num, 11, col, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 34, lab, 13, ACC if is_focal else INK, KR, "middle", 600 if is_focal else 400)

# 3) 화살표 먼저 그리기 (z-order: arrows before nodes)
# Corridor x between columns
C01 = (step_cx(0) + NW // 2 + step_cx(1) - NW // 2) // 2  # 260
C12 = (step_cx(1) + NW // 2 + step_cx(2) - NW // 2) // 2  # 432
C23 = (step_cx(2) + NW // 2 + step_cx(3) - NW // 2) // 2  # 604
C34 = (step_cx(3) + NW // 2 + step_cx(4) - NW // 2) // 2  # 776

x0, y0 = node_xy(0, 0)
x10, y10 = node_xy(1, 0)
x11, y11 = node_xy(1, 1)
x21, y21 = node_xy(2, 1)
x32, y32 = node_xy(3, 2)
x33, y33 = node_xy(3, 3)
x40, y40 = node_xy(4, 0)
x41, y41 = node_xy(4, 1)
x42, y42 = node_xy(4, 2)

m0 = y0 + NH // 2
m1 = y11 + NH // 2
m2 = y32 + NH // 2
m3 = y33 + NH // 2

# 1: Certificate(0,0) -> keymanager(1,1)
d.arrow([(x0 + NW, m0), (C01, m0), (C01, m1), (x11 - 2, m1)], INFO, "info", 1.5)
d.t(C01 - 12, m1 - 10, "1 키 생성", 13, INFO, KR, "end", 600)

# 2: keymanager(1,1) -> CertificateRequest(1,0) (vertical up, 38px)
d.arrow([(step_cx(1), y11), (step_cx(1), y10 + NH + 2)], INFO, "info", 1.5)
d.t(step_cx(1) + 12, LANE_Y0 + LANE_H - 8, "2 CSR", 12, INFO, MONO, "start", 600)

# 3: CertificateRequest(1,0) -> Approver(2,1)
d.arrow([(x10 + NW, m0), (C12, m0), (C12, m1), (x21 - 2, m1)], INFO, "info", 1.5)
d.t(C12 + 12, m0 + 4, "3 승인 요청", 13, INFO, KR, "start", 600)

# 4a (focal): Approver(2,1) -> Private CA(3,2)
d.arrow([(x21 + NW, m1), (C23, m1), (C23, m2), (x32 - 2, m2)], ACC, "acc", 1.6)
d.t(C23 + 12, m1 + 4, "4a CA 직접", 13, ACC, KR, "start", 600)

# 4b (branch): Approver(2,1) -> ACME(3,3) (exit bottom, dashed WARN)
d.arrow([(step_cx(2), y21 + NH), (step_cx(2), m3), (x33 - 2, m3)], WARN, "warn", 1.4, dash="5 4")
d.t(step_cx(2) + 12, m3 - 12, "4b ACME", 12, WARN, MONO, "start", 600)

# 5 (merge): ACME(3,3) joins Private CA(3,2) at C34 -> issuing(4,1)
d.path(f"M {x33 + NW} {m3} L {C34} {m3} L {C34} {m2}", WARN, 1.4, m=None, dash="5 4")
d.arrow([(x32 + NW, m2), (C34, m2), (C34, m1), (x41 - 2, m1)], OK, "ok", 1.5)
d.t(C34 - 12, m1 - 10, "5 체인 반환", 13, OK, KR, "end", 600)

# 6a: issuing(4,1) -> Secret(4,2) (vertical down, 38px)
d.arrow([(step_cx(4), y41 + NH), (step_cx(4), y42 - 2)], OK, "ok", 1.5)
d.t(step_cx(4) - 12, LANE_Y0 + 2 * LANE_H - 8, "6a 반영", 13, OK, KR, "end", 600)

# 6b: issuing(4,1) -> Certificate Ready(4,0) (vertical up, 38px)
d.arrow([(step_cx(4), y41), (step_cx(4), y40 + NH + 2)], OK, "ok", 1.5)
d.t(step_cx(4) - 12, LANE_Y0 + LANE_H - 8, "6b 확인", 13, OK, KR, "end", 600)


# 4) 노드 상자 그리기
def draw_node(j, k, col, l1, l2, l3, focal=False):
    x, y = node_xy(j, k)
    cx = x + NW // 2
    d.box(x, y, NW, NH, PAPER, col if focal else RULE, 0.8, r=8)
    d.tone(x, y, NW, NH, col, r=8, op="18" if focal else "12", sw=1.6 if focal else 1.2)
    f1 = KR if any("가" <= ch <= "힣" for ch in l1) else MONO
    s1 = 13 if f1 == KR else 12
    d.t(cx, y + 22, l1, s1, col, f1, "middle", 600)
    f2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
    s2 = 13 if f2 == KR else 11.5
    d.t(cx, y + 42, l2, s2, INK, f2, "middle")
    f3 = KR if any("가" <= ch <= "힣" for ch in l3) else MONO
    s3 = 13 if f3 == KR else 11.5
    d.t(cx, y + 61, l3, s3, MUTED, f3, "middle")


draw_node(0, 0, INFO, "Certificate", "app-tls · 2160h", "issuerRef 지정")
draw_node(1, 1, INFO, "keymanager", "임시 키 Secret", "rotationPolicy")
draw_node(1, 0, INFO, "CertificateRequest", "CSR · rev: 1", "requestmanager 생성")
draw_node(2, 1, INFO, "Approver", "Approved=True", "내장 · 정책 승인")
draw_node(3, 2, ACC, "Private CA 서명", "ca.secretName", "즉시 X.509 서명", focal=True)
draw_node(3, 3, WARN, "ACME 발급 분기", "Order · Challenge", "HTTP-01·DNS-01")
draw_node(4, 1, OK, "issuing 제어", "Secret 원자 갱신", "Issuing 조건 해제")
draw_node(4, 2, OK, "Secret app-tls", "tls.crt · tls.key", "ca.crt 저장")
draw_node(4, 0, OK, "Certificate 완료", "Ready=True", "readiness 가 기록")

# 5) 범례 (13px KR · 사용한 4색 모두 선언)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("CRD · 컨트롤러", INFO),
    ("Private CA 서명 (핵심)", ACC),
    ("ACME 분기", WARN),
    ("발급 완료 · Secret", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 44 + int(sum(13 if "가" <= ch <= "힣" else 8 for ch in lab))

out = os.path.join(ASSETS, "01-03.cert-manager-crd-flow.svg")
d.save(out)
print("wrote", out, W, H)
