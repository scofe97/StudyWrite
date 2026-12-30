#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 레인 셋(단일 홉 실패 · 2홉 frontend · 2홉 order-svc) × 단계 다섯(요청 · 1홉 · 주입 · 업스트림 · 결과)
"""단일 홉 동일 VirtualService(fault + retries 병용 실패)와 2홉 분리(frontend → order → product) 검증 흐름 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 1000, 592
LABEL_W = 104
STEP_W = 176
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 128
NODE_W = 148
NODE_H = 92
NODE_PAD = (LANE_H - NODE_H) // 2  # 18
Y_END = Y_LANES + N_LANES * LANE_H  # 520
LEG_Y = 544
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · SINGLE-HOP FAULT VS 2-HOP ISOLATION",
    "단일 홉 동일 VirtualService 실패와 2홉 분리 검증 흐름",
    "상단 단일 홉 트랙은 같은 VirtualService 에 fault 와 retries 를 함께 둘 때 http.fault 필터가 http.router 앞에서 "
    "503 로컬 응답(FI)을 즉시 반환해 재시도와 이상치 감지가 실행되지 않는 경로(A1~A2)를 보인다. "
    "하단 2홉 분리 트랙은 frontend Envoy 가 timeout 5s 와 재시도 3회(1+3x1s), outlierDetection 을 유지한 채 order-service 를 호출하고(B1), "
    "order-service 앱이 product-service 를 호출할 때(B2) 아웃바운드 order Envoy 가 delay 5s 또는 abort 503 을 주입하며(B3), "
    "order-service 앱이 200 폴백 없이 지연이나 503 을 상위로 전파해야(B4) frontend Envoy 에서 504 URX,UT · 503 UH · OUTLIER CHECK FAILED 가 정상 발동하는 경로를 보인다.",
    lead="단일 홉은 http.fault 로컬 반환(FI)으로 router 가 미실행되고, 2홉 분리는 앱 오류 전파로 상위 정책을 발동시킵니다",
)

# 1. 단계 헤더 (01..05, 03 INJECT 가 유일한 강조 열)
steps = [
    ("01", "REQUEST", False),
    ("02", "HOP 1", False),
    ("03", "INJECT", True),
    ("04", "PROPAGATE", False),
    ("05", "RESULT", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 구분선 (x1=16 사용 — dd-lint 범례 구분선 오탐 회피)
lanes = [
    ("단일 홉", "FAIL", BAD),
    ("2홉 상위", "HOP 1", INFO),
    ("2홉 하위", "HOP 2", ACC),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 52, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 74, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 대각선 금지, 화살표 직접 번호 A1~A2 · B1~B4)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x04, y04, w04, h04 = node_rect(0, 4)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], BAD, "bad", 1.5)
d.t((x00 + w00 + x01) // 2, lane_cy(0) - 14, "A1", 11, BAD, MONO, "middle", 600)

d.arrow([(x01 + w01, lane_cy(0)), (x04, lane_cy(0))], BAD, "bad", 1.4, "5 4")
d.t((x01 + w01 + x04) // 2, lane_cy(0) - 14, "A2 로컬 단락 (router 미도달)", 13, BAD, KR, "middle", 600)

x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x14, y14, w14, h14 = node_rect(1, 4)
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)
d.t((x10 + w10 + x11) // 2, lane_cy(1) - 14, "B1", 11, INFO, MONO, "middle", 600)

# 교차 레인 화살표 B2: order-service -> order 아웃바운드 Envoy (product 향 호출 가로채기)
x22, y22, w22, h22 = node_rect(2, 2)
d.arrow([(x11 + w11, lane_cy(1)), (step_cx(2), lane_cy(1)), (step_cx(2), y22)], ACC, "acc", 1.8)
d.o.append(f'<rect x="{step_cx(2) - 70}" y="{lane_cy(1) - 34}" width="140" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(2), lane_cy(1) - 20, "B2 product 향 호출", 13, ACC, KR, "middle", 600)

# B3: 주입 결과 -> order 앱 전파
x23, y23, w23, h23 = node_rect(2, 3)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 14, "B3", 11, OK, MONO, "middle", 600)

# B4: order 앱 응답 -> 상위 frontend Envoy 관측
d.arrow([(x23 + w23, lane_cy(2)), (step_cx(4), lane_cy(2)), (step_cx(4), y14 + h14)], OK, "ok", 1.5)
b4_mid = (x23 + w23 + step_cx(4)) // 2
d.t(b4_mid, lane_cy(2) + 24, "B4 상위 전달", 13, OK, KR, "middle", 600)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col) — 모든 문자열 폭 <= NODE_W(148)
nodes = [
    # Lane 0: 단일 홉 실패 트랙
    (0, 0, "시작: GET /orders", "단일 VS 혼재", "fault + retries", False, BAD),
    (0, 1, "http.fault 개입", "503 로컬 반환", "FLAGS: FI", False, BAD),
    (0, 4, "router 미도달", "retries·outlier 0", "퇴출 미발동", False, BAD),
    # Lane 1: 2홉 상위 호출자
    (1, 0, "frontend Envoy", "timeout 5s·1+3×1s", "outlier 5xx=5", False, INFO),
    (1, 1, "order-service 앱", "헤더 전파 · 하위 호출", "product-service 향", False, MUTED),
    (1, 4, "frontend 발동", "504 URX,UT · 503 UH", "OUTLIER CHECK FAILED", False, OK),
    # Lane 2: 2홉 하위 주입 및 앱 전파
    (2, 2, "order 아웃바운드", "Envoy http.fault", "delay 5s · abort 503", True, ACC),
    (2, 3, "order 앱 전파", "지연 5s · 503 반환", "200 폴백 금지", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    d.t(cx, y + 24, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 50, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 74, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("단일 홉 단락(실패)", BAD),
        ("상위 홉 정책", INFO),
        ("하위 아웃바운드 주입", ACC),
        ("앱 오류 전파·정책 발동", OK),
    ],
)

out = ASSETS / "03-03.fault-vs-retry-tracks.svg"
d.save(str(out))
print(f"wrote {out.name}")
