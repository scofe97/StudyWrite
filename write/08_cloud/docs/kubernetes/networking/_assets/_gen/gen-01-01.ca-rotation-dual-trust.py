#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process — 발급 CA 교체 시 노드·레지스트리 CA, 앱 truststore, Ingress·Gateway 3개 레인의 이중 신뢰 3단계(선행 추가 → 공존 검증 · Secret 교체(focal) → 구 CA 제거) 절차.
"""발급 CA 교체 이중 신뢰 3단계 절차 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 604
LABEL_W = 116
N_STEPS = 4
SLOT_W = 208
RIGHT_PAD = 12
assert LABEL_W + N_STEPS * SLOT_W + RIGHT_PAD == W

HEADER_Y = 92
BAND_Y = 140
BAND_H = 28
LANE_Y0 = 180
LANE_H = 120
N_LANES = 3
NW, NH = 168, 92
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 16  # 556
assert H - (LEGEND_Y + 24) >= 16

d = D(
    W,
    H,
    "KUBERNETES · CA ROTATION PROCESS",
    "발급 CA 교체 — 이중 신뢰 3단계 절차",
    "발급 CA 교체 시 노드·레지스트리 CA 와 앱 truststore 에 새 Root CA 를 먼저 추가해 구·신 CA 공존 구간을 열고, openssl verify -untrusted 와 keytool -list 검증을 통과한 뒤 Ingress TLS Secret 을 교체하며, 전환 완료 후 구 CA 를 제거하는 3단계 절차.",
    lead=None,
)
d.t(
    12,
    74,
    "노드와 앱에 새 Root CA 를 먼저 넣고 공존 검증을 통과한 뒤에만 Ingress TLS Secret 을 교체한다",
    13,
    MUTED,
    KR,
    "start",
)

STEPS = [
    ("1", "시작: 신뢰 선행", INFO, False),
    ("2-1", "공존 검증 게이트", WARN, False),
    ("2-2", "TLS Secret 교체", ACC, True),
    ("3", "구 CA 제거", OK, False),
]

LANES = [
    ("노드 · 런타임", "레지스트리 CA", "NODE"),
    ("앱 파드", "truststore", "APP"),
    ("Ingress", "Gateway TLS", "EDGE"),
]


def step_cx(j):
    return LABEL_W + j * SLOT_W + SLOT_W // 2


def node_xy(j, k):
    x = step_cx(j) - NW // 2
    y = LANE_Y0 + k * LANE_H + (LANE_H - NH) // 2
    return x, y


# 1) 배경 레인 띠와 구분선 (z-order 최하단; 레인 구분선은 x1=16 으로 범례 구분선 x1=12 와 분리)
for k, (ln1, ln2, _key) in enumerate(LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}06" stroke="none"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.7)
    cy = ly + LANE_H // 2
    f1 = KR if any("가" <= ch <= "힣" for ch in ln1) else MONO
    s1 = 13 if f1 == KR else 12
    f2 = KR if any("가" <= ch <= "힣" for ch in ln2) else MONO
    s2 = 13 if f2 == KR else 11
    lx_mid = 16 + (LABEL_W - 16) // 2
    d.t(lx_mid, cy - 6, ln1, s1, INK, f1, "middle", 600)
    d.t(lx_mid, cy + 16, ln2, s2, MUTED, f2, "middle")

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.7)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 2) 상단 단계 헤더 칩 (1, 2-1, 2-2 focal, 3)
for j, (num, lab, col, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    d.o.append(
        f'<rect x="{cx - 20}" y="{HEADER_Y}" width="40" height="18" rx="9" '
        f'fill="{col}24" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(cx, HEADER_Y + 13, num, 11, col, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, lab, 13, ACC if is_focal else INK, KR, "middle", 600 if is_focal else 500)

# 3) 이중 신뢰 공존 구간 vs 신 CA 단독 전환 상태 띠
dual_x = node_xy(0, 0)[0]
dual_w = (node_xy(2, 0)[0] + NW) - dual_x  # 584
d.tone(dual_x, BAND_Y, dual_w, BAND_H, WARN, r=4, op="12", sw=1.0)
d.t(dual_x + dual_w // 2, BAND_Y + 19, "이중 신뢰 구간 · 구 CA + 신 CA 공존 유지", 13, WARN, KR, "middle", 600)

solo_x = node_xy(3, 0)[0]
d.tone(solo_x, BAND_Y, NW, BAND_H, OK, r=4, op="12", sw=1.0)
d.t(solo_x + NW // 2, BAND_Y + 19, "신 CA 단독 유지", 13, OK, KR, "middle", 600)

# 4) 화살표 먼저 그리기 (z-order: arrows before nodes)
x0, y0 = node_xy(0, 0)
x1, y1 = node_xy(1, 0)
x2, y2 = node_xy(2, 2)
x3, y3 = node_xy(3, 0)
_, y_app = node_xy(0, 1)

m0 = y0 + NH // 2       # 240 (NODE)
m1 = y_app + NH // 2    # 360 (APP)
m2 = y2 + NH // 2       # 480 (EDGE)

C01 = (x0 + NW + x1) // 2    # 324
C23 = (x2 + NW + x3) // 2    # 740
cx2 = step_cx(2)             # 636
cx3 = step_cx(3)             # 844

# 1a: NODE(0) -> NODE(1)
d.arrow([(x0 + NW, m0), (x1 - 2, m0)], INFO, "info", 1.5)
d.t(C01, m0 - 12, "1a", 12, INFO, MONO, "middle", 600)

# 1b: APP(0) -> APP(1)
d.arrow([(x0 + NW, m1), (x1 - 2, m1)], INFO, "info", 1.5)
d.t(C01, m1 - 12, "1b", 12, INFO, MONO, "middle", 600)

# 2a (focal-in): NODE(1) -> EDGE(2) top-right
d.arrow([(x1 + NW, m0), (cx2 + 24, m0), (cx2 + 24, y2 - 2)], ACC, "acc", 1.6)
d.t((x1 + NW + cx2 + 24) // 2, m0 - 12, "2a 검증 OK", 13, ACC, KR, "middle", 600)

# 2b (focal-in): APP(1) -> EDGE(2) top-left
d.arrow([(x1 + NW, m1), (cx2 - 24, m1), (cx2 - 24, y2 - 2)], ACC, "acc", 1.6)
d.t((x1 + NW + cx2 - 24) // 2 + 10, m1 - 12, "2b 공존 OK", 13, ACC, KR, "middle", 600)

# 3a (focal-out): EDGE(2) -> NODE(3) via corridor C23
d.arrow([(x2 + NW, m2 - 16), (C23, m2 - 16), (C23, m0), (x3 - 2, m0)], OK, "ok", 1.5)
d.t(C23 - 10, m0 - 12, "3a 전환 후", 13, OK, KR, "end", 600)

# 3b (focal-out): EDGE(2) -> APP(3) bottom via open col 3 lane 2
d.arrow([(x2 + NW, m2 + 16), (cx3, m2 + 16), (cx3, y_app + NH + 2)], OK, "ok", 1.5)
d.t(cx3 - 12, m2 + 2, "3b 전환 후", 13, OK, KR, "end", 600)


# 5) 노드 상자 그리기 (빈 셀은 그리지 않음 — Process 스펙 규약)
def draw_node(j, k, col, l1, l2, l3, focal=False):
    x, y = node_xy(j, k)
    cx = x + NW // 2
    role_key = LANES[k][2]
    d.box(x, y, NW, NH, PAPER, col if focal else RULE, 0.8, r=8)
    d.tone(x, y, NW, NH, col, r=8, op="18" if focal else "12", sw=1.6 if focal else 1.2)
    # Role badge (top-left, h=16, rx=3)
    rw = 42
    d.o.append(
        f'<rect x="{x + 8}" y="{y + 7}" width="{rw}" height="16" rx="3" '
        f'fill="{col}26" stroke="{col}" stroke-width="0.8"/>'
    )
    d.t(x + 8 + rw // 2, y + 19, role_key, 10, col, MONO, "middle", 600)
    # Content lines
    f1 = KR if any("가" <= ch <= "힣" for ch in l1) else MONO
    s1 = 13 if f1 == KR else 12
    d.t(cx, y + 42, l1, s1, col, f1, "middle", 600)
    f2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
    s2 = 13 if f2 == KR else 11
    d.t(cx, y + 62, l2, s2, INK, f2, "middle")
    f3 = KR if any("가" <= ch <= "힣" for ch in l3) else MONO
    s3 = 13 if f3 == KR else 11
    d.t(cx, y + 82, l3, s3, MUTED, f3, "middle")


draw_node(0, 0, INFO, "새 Root CA 추가", "update-ca-trust", "구 CA + 신 CA 공존")
draw_node(0, 1, INFO, "truststore 갱신", "truststore.p12", "rollout restart")

draw_node(1, 0, WARN, "노드 체인 검증", "openssl verify", "-untrusted → OK")
draw_node(1, 1, WARN, "별칭 공존 확인", "keytool -list", "구·신 CA 별칭 출력")

draw_node(2, 2, ACC, "TLS Secret 교체", "create secret tls", "dry-run → apply", focal=True)

draw_node(3, 0, OK, "노드 구 CA 제거", "update-ca-trust", "pull 전환 확인 후")
draw_node(3, 1, OK, "앱 구 CA 제거", "truststore.p12", "호출 전환 후 재기동")

# 6) 범례 (13px KR · 사용한 4색 모두 선언 · 구분선 x1=12 sw=0.8)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("1단계 · 신뢰 선행", INFO),
    ("2단계 · 공존 검증", WARN),
    ("2단계 · Secret 교체 (핵심)", ACC),
    ("3단계 · 구 CA 제거", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 44 + int(sum(13 if "가" <= ch <= "힣" else 8 for ch in lab))

out = os.path.join(ASSETS, "01-01.ca-rotation-dual-trust.svg")
d.save(out)
print("wrote", out, W, H)
