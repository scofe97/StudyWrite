#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 앱 직접 mTLS, Ingress/Gateway 종단(XFCC·재암호화), Service Mesh(Envoy Sidecar SPIFFE) 3계층의 TLS 종단 지점과 평문·암호화 구간 대조
"""앱 직접·Ingress/Gateway·Service Mesh 3계층의 TLS 종단 위치와 신원 검증 경계를 상하 3트랙으로 비교한다.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 960, 668
assert W % 4 == 0 and H % 4 == 0

LEG_Y = 620
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "ARCHITECTURE · THREE-LAYER MTLS BOUNDARIES",
    "앱·Ingress·Mesh 3계층 TLS 종단과 신원 경계",
    "같은 GET /orders 요청이 앱 직접 mTLS, Ingress/Gateway 종단(XFCC 전달·BackendTLSPolicy 재암호화), "
    "Service Mesh(Envoy 사이드카 SPIFFE mTLS)를 지날 때 어느 구간이 암호화되거나 평문으로 남고 "
    "누가 클라이언트 인증서를 검증하는지 상하 3트랙으로 대조한다.",
    lead="같은 GET /orders 요청도 mTLS 적용 계층에 따라 암호화 구간, 평문 잔존 위치, 신원 검증 주체가 달라집니다",
)


def draw_zone(x, y, w, h, label, size=13, c=MUTED):
    """dd.py 를 수정하지 않고 점선 영역 테두리와 paper 마스크 라벨을 그린다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum(
        size * (0.9 if "가" <= ch <= "힣" else 0.3 if ch in " ·-()" else 0.6)
        for ch in str(label)
    ) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - round(size * 0.72, 1)}" '
        f'width="{round(tw, 1)}" height="{round(size * 1.44, 1)}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + round(size * 0.36, 1), label, size, c, KR if kr else MONO, "start", 600)


# ── 1. 영역(Zone) 먼저 배치 (z-order: zones → arrows → nodes) ───────────────
draw_zone(20, 104, 920, 132, "트랙 A · 앱 직접 mTLS", 13, OK)
draw_zone(20, 260, 920, 152, "트랙 B · Ingress · Gateway 종단", 13, ACC)
draw_zone(20, 436, 920, 156, "트랙 C · Service Mesh (SPIFFE)", 13, OK)
draw_zone(36, 468, 368, 108, "송신 order-api", 13, MUTED)
draw_zone(556, 468, 368, 108, "수신 billing-api", 13, MUTED)


# ── 2. 직각 화살표 (대각선 금지, z-order상 노드 뒤) ─────────────────────────
d.arrow([(220, 176), (376, 176)], OK, "ok", 1.8)
d.arrow([(556, 176), (712, 176)], OK, "ok", 1.8)

d.arrow([(212, 340), (348, 340)], OK, "ok", 1.8)
d.arrow([(572, 312), (724, 312)], BAD, "bad", 1.6, dash="5,4")
d.arrow([(572, 368), (724, 368)], WARN, "warn", 1.6)

d.arrow([(144, 524), (244, 524)], WARN, "warn", 1.5, dash="5,4")
d.arrow([(388, 524), (568, 524)], OK, "ok", 2.0)
d.arrow([(712, 524), (812, 524)], WARN, "warn", 1.5, dash="5,4")


# ── 3. 노드 배치 ─────────────────────────────────────────────────────────────
# 트랙 A
d.box(36, 136, 184, 80, PAPER2, RULE, 1.0, 6)
d.t(128, 160, "시작: GET /orders", 13, INK, KR, weight=600)
d.t(128, 182, "클라이언트 앱", 13, INK, KR)
d.t(128, 202, "client.crt · KeyStore", 11, MUTED, MONO)

d.box(380, 144, 176, 64, PAPER2, RULE, 1.0, 6)
d.t(468, 170, "L4 LB · Passthrough", 13, INK, KR, weight=600)
d.t(468, 192, "SNI 전달", 13, MUTED, KR)

d.tone(716, 136, 208, 80, OK, r=6, op="12", sw=1.2)
d.t(820, 160, "백엔드 앱", 13, OK, KR, weight=600)
d.t(820, 182, "server.crt · TrustStore", 11, INK, MONO)
d.t(820, 202, "DN · CN · SAN 검사", 13, MUTED, KR)

d.t(298, 162, "A1 TLS 1.3 mTLS", 11, OK, MONO, weight=600)
d.t(298, 198, "암호문 통과", 13, MUTED, KR)
d.t(634, 162, "A2 종단간 암호화", 13, OK, KR, weight=600)
d.t(634, 198, "평문 구간 0", 13, MUTED, KR)

# 트랙 B
d.box(36, 296, 176, 88, PAPER2, RULE, 1.0, 6)
d.t(124, 322, "외부 클라이언트", 13, INK, KR, weight=600)
d.t(124, 344, "GET /orders", 11, MUTED, MONO)
d.t(124, 366, "client.crt 제시", 13, MUTED, KR)

# FOCAL NODE (유일한 accent 1곳)
d.tone(352, 292, 220, 96, ACC, r=6, op="16", sw=1.5)
d.t(462, 316, "Ingress · Gateway", 13, ACC, KR, weight=600)
d.t(462, 338, "TLS 종료 · 신원 검증", 13, INK, KR)
d.t(462, 358, "tls.frontend / MUTUAL", 11, ACC, MONO)
d.t(462, 376, "XFCC (SANITIZE_SET)", 11, MUTED, MONO)

d.box(728, 292, 196, 96, PAPER2, RULE, 1.0, 6)
d.t(826, 318, "백엔드 앱 파드", 13, INK, KR, weight=600)
d.t(826, 342, "XFCC 신뢰 경계", 13, BAD, KR)
d.t(826, 368, "직접 우회 차단 필수", 13, MUTED, KR)

d.t(280, 326, "B1 외부 mTLS", 13, OK, KR, weight=600)
d.t(280, 362, "진입점 검증", 13, MUTED, KR)
d.t(648, 300, "B2a 평문 + XFCC", 13, BAD, KR, weight=600)
d.t(648, 356, "B2b 재암호화", 13, WARN, KR, weight=600)
d.t(648, 392, "BackendTLSPolicy", 11, WARN, MONO)

# 트랙 C
d.box(48, 492, 96, 64, PAPER2, RULE, 1.0, 6)
d.t(96, 518, "앱 A", 13, INK, KR, weight=600)
d.t(96, 540, "HTTP 평문", 13, MUTED, KR)

d.tone(248, 492, 140, 64, OK, r=6, op="12", sw=1.2)
d.t(318, 516, "Envoy 사이드카", 13, OK, KR, weight=600)
d.t(318, 538, "sa/order-api", 11, INK, MONO)

d.tone(572, 492, 140, 64, OK, r=6, op="12", sw=1.2)
d.t(642, 516, "Envoy 사이드카", 13, OK, KR, weight=600)
d.t(642, 538, "PeerAuth STRICT", 11, INK, MONO)

d.box(816, 492, 96, 64, PAPER2, RULE, 1.0, 6)
d.t(864, 518, "앱 B", 13, INK, KR, weight=600)
d.t(864, 540, "HTTP 평문", 13, MUTED, KR)

d.t(194, 510, "C1 루프백", 13, WARN, KR, weight=600)
d.t(194, 546, "127.0.0.1", 11, MUTED, MONO)

d.t(478, 508, "C2 SPIFFE mTLS", 11, OK, MONO, weight=600)
d.t(478, 546, "24h X.509-SVID", 11, OK, MONO)
d.t(478, 566, "…/sa/order-api", 11, MUTED, MONO)

d.t(762, 510, "C3 루프백", 13, WARN, KR, weight=600)
d.t(762, 546, "src 127.0.0.6", 11, MUTED, MONO)


# ── 4. 범례 (viewBox 960 폭 안에 여유 있게 배치) ────────────────────────────
d.legend(
    LEG_Y,
    [
        ("mTLS 암호화", OK),
        ("TLS 종료 경계 (focal)", ACC),
        ("루프백 · 재암호화", WARN),
        ("종단 뒤 평문", BAD),
    ],
)

out = os.path.join(ASSETS, "01-04.three-layer-mtls-boundaries.svg")
d.save(out)
print("wrote", out)
