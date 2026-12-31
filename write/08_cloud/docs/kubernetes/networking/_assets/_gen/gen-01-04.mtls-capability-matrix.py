#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix — 앱 직접·Ingress/Gateway·Service Mesh(SPIFFE)·CNI WireGuard 4방식 × 5평가 축 교차 행렬
"""mTLS 3계층(앱 직접·Ingress/Gateway·Service Mesh SPIFFE)과 CNI WireGuard 4방식을 5개 평가 축으로 비교하는 교차 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

# ── §1 Inputs ───────────────────────────────────────────────────────────────
ROLES = [
    ("앱 직접 mTLS", "App · PCR v1.37"),
    ("Ingress · Gateway", "Terminate · XFCC"),
    ("Service Mesh", "Sidecar · SPIFFE"),
    ("CNI WireGuard", "커널 L3 터널"),
]

COMPONENTS = [
    ("동일 노드 암호화", "Pod↔Pod", KR),
    ("파드 · SA 신원", "Identity", KR),
    ("앱 무수정 회전", "Rotation", KR),
    ("L7 인가 연계", "Authz", KR),
    ("외부 VM 확장", "Hybrid", KR),
]

# cells[(row, col)] = (value, sub, tone, is_focal)
# tone: "ok" | "warn" | "bad" | "focal"
CELLS = {
    # Row 0: 동일 노드 암호화
    (0, 0): ("지원", "프로세스 종단간", "ok", False),
    (0, 1): ("조건부", "BackendTLSPolicy", "warn", False),
    (0, 2): ("사이드카 간", "루프백 평문", "ok", False),
    (0, 3): ("미지원", "동일 노드 평문", "bad", False),
    # Row 1: 파드 · SA 신원 (Col 2 가 유일한 Focal)
    (1, 0): ("수동 · 앱 관리", "DN · CN · SAN", "warn", False),
    (1, 1): ("종단 시 단절", "XFCC 헤더 위임", "warn", False),
    (1, 2): ("SPIFFE SVID", "SA 자동 결합 · 24h", "focal", True),
    (1, 3): ("미지원", "노드 공개키 단위", "bad", False),
    # Row 2: 앱 무수정 회전
    (2, 0): ("앱 변경 필요", "SSL Bundle · PCR", "warn", False),
    (2, 1): ("진입점 자동", "Watch · SDS 갱신", "ok", False),
    (2, 2): ("자동 회전", "pilot-agent SDS", "ok", False),
    (2, 3): ("키 교환 자동", "CiliumNode 게시", "ok", False),
    # Row 3: L7 인가 연계
    (3, 0): ("앱 직접 구현", "언어별 편차", "warn", False),
    (3, 1): ("진입점 한정", "Passthrough 불가", "warn", False),
    (3, 2): ("지원", "AuthzPolicy L7", "ok", False),
    (3, 3): ("미지원", "L3 터널 전용", "bad", False),
    # Row 4: 외부 VM 확장
    (4, 0): ("동일 모델", "키 배포 부담", "ok", False),
    (4, 1): ("남북 집중", "동서 확장 한계", "warn", False),
    (4, 2): ("조건부", "EW GW · SPIRE", "warn", False),
    (4, 3): ("클러스터 한정", "외부 VPN 별도", "bad", False),
}

# ── §2 Layout formulas (4의 배수, W=920 → 12px/920 = 1.304% >= 1.3%) ───────
LEFT_PAD = 12
RIGHT_PAD = 40
COMP_COL_W = 184
COMP_ROLE_GAP = 12
ROLE_COL_W = 156
ROLE_COL_GAP = 16
HEADER_Y = 92
HEADER_H = 56
ROW_Y0 = 160
ROW_H = 48
ROW_STRIDE = 56

N_ROLES = len(ROLES)
N_COMPS = len(COMPONENTS)

W = (
    LEFT_PAD
    + COMP_COL_W
    + COMP_ROLE_GAP
    + N_ROLES * ROLE_COL_W
    + (N_ROLES - 1) * ROLE_COL_GAP
    + RIGHT_PAD
)
ROWS_BOTTOM = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48

assert W == 920 and W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def role_cx(j):
    return role_x(j) + ROLE_COL_W // 2


def row_y(k):
    return ROW_Y0 + k * ROW_STRIDE


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "SECURITY MATRIX · MTLS CAPABILITY COMPARISON",
    "mTLS 4방식 역량 · 제약 교차 행렬",
    "앱 직접 mTLS, Ingress/Gateway, Service Mesh(SPIFFE), CNI WireGuard 4방식을 "
    "동일 노드 암호화, 파드/ServiceAccount 신원, 앱 무수정 회전, L7 인가 연계, 외부 VM 확장 "
    "5개 평가 축으로 비교한 교차 행렬이다. Service Mesh 의 SPIFFE X.509-SVID 자동 결합이 "
    "유일한 focal 칸이며, CNI WireGuard 는 동일 노드 평문·파드 신원 미지원 제약을 드러낸다.",
    lead="4방식 × 5평가 축 교차 비교 — 파드·ServiceAccount 신원과 앱 무수정 자동 회전의 결합이 Service Mesh 의 핵심 차별점입니다",
)

# ── 헤더 행 (y=92, h=56) ────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 24, "평가 축", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 44, "vs. 암호화 계층", 12, MUTED, KR)

for j, (name, code) in enumerate(ROLES):
    rx = role_x(j)
    cx = role_cx(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx, HEADER_Y + 24, name, 13, INK, KR if has_kr(name) else MONO, weight=600)
    d.t(cx, HEADER_Y + 44, code, 12 if has_kr(code) else 11, MUTED, KR if has_kr(code) else MONO)

# ── 데이터 행 (y = 160 + k*56, h=48) ───────────────────────────────────────
for k, (comp_name, hint, fam) in enumerate(COMPONENTS):
    ry = row_y(k)
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + 12, ry + 22, comp_name, 13, INK, fam, anchor="start", weight=600)
    d.t(LEFT_PAD + 12, ry + 40, hint, 11, MUTED, MONO, anchor="start")

    for j in range(N_ROLES):
        val, sub, tone, is_focal = CELLS[(k, j)]
        rx = role_x(j)
        cx = role_cx(j)

        if is_focal:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, ACC, r=4, op="18", sw=1.5)
            val_col, sub_col = ACC, INK
        elif tone == "ok":
            d.tone(rx, ry, ROLE_COL_W, ROW_H, OK, r=4, op="12", sw=1.0)
            val_col, sub_col = OK, MUTED
        elif tone == "warn":
            d.tone(rx, ry, ROLE_COL_W, ROW_H, WARN, r=4, op="12", sw=1.0)
            val_col, sub_col = WARN, MUTED
        else:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, BAD, r=4, op="12", sw=1.0)
            val_col, sub_col = BAD, MUTED

        d.t(cx, ry + 21, val, 13 if has_kr(val) else 12, val_col, KR if has_kr(val) else MONO, weight=600)
        d.t(cx, ry + 39, sub, 12 if has_kr(sub) else 11, sub_col, KR if has_kr(sub) else MONO)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("직접 지원", OK),
        ("핵심 차별점 (focal)", ACC),
        ("조건부 · 제약 있음", WARN),
        ("미지원 · 한계", BAD),
    ],
)

out = os.path.join(ASSETS, "01-04.mtls-capability-matrix.svg")
d.save(out)
print("wrote", out)
