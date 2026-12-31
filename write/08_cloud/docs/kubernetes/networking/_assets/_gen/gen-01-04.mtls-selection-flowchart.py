#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 트래픽 방향 → 파드 신원·L7 인가 → 서비스 규모·메시 역량 → 외부 VM 편입 의사결정 흐름도
"""트래픽 방향·파드 신원 요구·서비스 규모·외부 VM 편입 여부에 따라 mTLS 계층을 고르는 선택 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 836
assert W % 4 == 0 and H % 4 == 0

CX_L = 228          # 좌측 주 분기 흐름 중심 x
DIAM_HW = 136       # 마름모 반폭 (92..364)
DIAM_HH = 44        # 마름모 반높이
RES_X = 488         # 우측 선택 결과 종단 타원 x (488..896)
RES_W = 408
RES_H = 68
RES_CX = RES_X + RES_W // 2  # 692

LEG_Y = 788
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · MTLS ARCHITECTURE SELECTION",
    "mTLS 적용 계층 선택 의사결정 흐름도",
    "트래픽 방향(남북 외부 진입 대 동서 내부 통신), 파드·ServiceAccount 신원과 L7 인가 필요 여부, "
    "다언어 서비스 규모와 메시 운영 역량, 클러스터 외부 레거시 VM 편입 여부 네 갈림길을 거쳐 "
    "Ingress/Gateway mTLS, CNI WireGuard, 앱 직접 mTLS+PodCertificateRequest, "
    "Service Mesh(SPIFFE), Service Mesh+East-West Gateway/SPIRE 중 적합한 계층을 고른다.",
    lead="트래픽 방향·신원 단위·운영 역량·외부 VM 네 조건으로 과잉 도입과 보안 공백을 피합니다",
)

# ── 1. 직각 연결선 먼저 그림 (z-order: arrows → shapes) ─────────────────────
d.arrow([(CX_L, 160), (CX_L, 196)], INFO, "info")
d.arrow([(CX_L, 288), (CX_L, 324)], INFO, "info")
d.arrow([(CX_L, 416), (CX_L, 452)], ACC, "acc")
d.arrow([(CX_L, 544), (CX_L, 580)], OK, "ok")
d.arrow([(CX_L, 672), (CX_L, 712)], OK, "ok")

d.arrow([(CX_L + DIAM_HW, 244), (RES_X - 4, 244)], WARN, "warn")
d.arrow([(CX_L + DIAM_HW, 372), (RES_X - 4, 372)], INFO, "info")
d.arrow([(CX_L + DIAM_HW, 500), (RES_X - 4, 500)], WARN, "warn")
d.arrow([(CX_L + DIAM_HW, 628), (RES_X - 4, 628)], OK, "ok")

# ── 2. 좌측 주 흐름 도형 (Start Oval / Diamonds / Bottom End Oval) ──────────
d.tone(36, 96, 384, 64, INFO, r=24, op="12", sw=1.1)
d.t(CX_L, 122, "1 시작: mTLS 보호 대상 트래픽 분류", 13, INK, KR, weight=600)
d.t(CX_L, 144, "남북 진입 vs 동서 서비스 통신", 12, MUTED, KR)


def draw_diamond(cy, stroke, fill, sw, line1, line2, l1_col):
    pts = (
        f"{CX_L},{cy - DIAM_HH} {CX_L + DIAM_HW},{cy} "
        f"{CX_L},{cy + DIAM_HH} {CX_L - DIAM_HW},{cy}"
    )
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(CX_L, cy - 6, line1, 13, l1_col, KR, weight=600)
    d.t(CX_L, cy + 14, line2, 12, INK, KR)


draw_diamond(244, INFO, PAPER2, 1.1, "2 트래픽 방향", "남북 외부 고객 · 파트너?", INFO)
draw_diamond(372, INFO, PAPER2, 1.1, "3 신원 · 인가 요구", "파드 · SA 신원 필수?", INFO)
draw_diamond(500, ACC, f"{ACC}16", 1.5, "4 규모 · 운영 역량", "다언어 · 메시 운영 가능?", ACC)
draw_diamond(628, OK, PAPER2, 1.1, "5 하이브리드 경계", "외부 레거시 VM 편입?", OK)

# Step 5b: 하단 종단 타원 (y=716..772, h=56)
d.tone(32, 716, 392, 56, OK, r=24, op="14", sw=1.2)
d.t(CX_L, 740, "5b Service Mesh + EW GW · SPIRE", 12, OK, MONO, weight=600)
d.t(CX_L, 760, "AUTO_PASSTHROUGH · WorkloadEntry", 11, INK, MONO)

# ── 3. 우측 선택 결과 종단 타원 (rx=24) ────────────────────────────────────
d.tone(RES_X, 210, RES_W, RES_H, WARN, r=24, op="12", sw=1.2)
d.t(RES_CX, 236, "2a Ingress · Gateway mTLS", 13, WARN, KR, weight=600)
d.t(RES_CX, 258, "tls.frontend · XFCC · BackendTLSPolicy", 11, INK, MONO)

d.tone(RES_X, 338, RES_W, RES_H, INFO, r=24, op="12", sw=1.2)
d.t(RES_CX, 364, "3a CNI WireGuard 투명 암호화", 13, INFO, KR, weight=600)
d.t(RES_CX, 386, "노드 간 커널 암호화 · 동일 노드 평문 수용", 12, MUTED, KR)

d.tone(RES_X, 466, RES_W, RES_H, WARN, r=24, op="12", sw=1.2)
d.t(RES_CX, 492, "4a 앱 직접 mTLS + PCR (v1.37)", 13, WARN, KR, weight=600)
d.t(RES_CX, 514, "SSL Bundle reload-on-update · 소규모 · 단일 스택", 12, MUTED, KR)

d.tone(RES_X, 594, RES_W, RES_H, OK, r=24, op="14", sw=1.2)
d.t(RES_CX, 620, "5a Service Mesh (SPIFFE mTLS)", 13, OK, KR, weight=600)
d.t(RES_CX, 642, "Sidecar · Ambient ztunnel · 24h SVID 자동 회전", 12, INK, KR)

# ── 4. 분기 라벨 ────────────────────────────────────────────────────────────
d.t(CX_L + 14, 308, "아니오 (동서)", 12, INFO, KR, anchor="start")
d.t(CX_L + 14, 436, "예 (신원 필수)", 12, ACC, KR, anchor="start")
d.t(CX_L + 14, 564, "예 (다언어 · 메시)", 12, OK, KR, anchor="start")
d.t(CX_L + 14, 694, "예 (VM 편입)", 12, OK, KR, anchor="start")

d.t(424, 232, "예 (남북)", 12, WARN, KR)
d.t(424, 360, "아니오 (암호화만)", 12, INFO, KR)
d.t(424, 488, "아니오 (소규모)", 12, WARN, KR)
d.t(424, 616, "아니오 (K8s 전용)", 12, OK, KR)

# ── 5. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("평가 분기 · 경량 대안", INFO),
        ("핵심 판단 기준 (focal)", ACC),
        ("조건부 · 진입점 선택", WARN),
        ("서비스 메시 최종 선택", OK),
    ],
)

out = os.path.join(ASSETS, "01-04.mtls-selection-flowchart.svg")
d.save(out)
print("wrote", out)
