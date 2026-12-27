#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""AWS 데이터 전송 경로·단가 대조 — 비효율 경로(Cross-AZ·NAT·Egress) vs 절감 경로(동일 AZ·Gateway Endpoint·CloudFront).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

W, H = 1000, 560
LABEL_W = 104
STEP_W = 220
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 116
NODE_W = 168
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 488
LEG_Y = 512
assert all(v % 4 == 0 for v in (W, H, LABEL_W, STEP_W, RIGHT_PAD, Y_START, HEADER_H, Y_LANES, LANE_H, NODE_W, NODE_H, NODE_PAD, Y_END, LEG_Y))
assert H - (LEG_Y + 24) >= 16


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
    "AWS DATA FLOW · EGRESS COST PATHS",
    "네트워크 전송 경로별 과금 대조 (us-east-1 기준)",
    "상단 비효율 경로(A1~A3)는 App Pod(AZ-a)의 송신 요청이 Cross-AZ($0.01/GB 양방향)와 NAT Gateway($0.045/GB)를 거쳐 "
    "S3·외부 Egress($0.09/GB)로 나가며 과금이 누적됩니다. "
    "중단 S3 절감 경로(B1~B3)는 동일 AZ 라우팅($0)과 Gateway VPC Endpoint($0)로 AWS 내부 백본에 직결하고, "
    "하단 외부 전송 절감 경로(C1~C3)는 S3·ALB 원본의 외부 응답을 Origin→CloudFront($0)와 월 1TB 무료 캐시로 오프로드합니다.",
    lead="AWS us-east-1 대표 요금 기준 · Cross-AZ·NAT·인터넷 직통(A1~A3) 대신 동일 AZ·Gateway Endpoint(B1~B3)·CloudFront(C1~C3)로 우회합니다",
)

# 1. 단계 헤더 (03 GATEWAY 가 유일한 Focal)
steps = [
    ("01", "SOURCE", False),
    ("02", "AZ HOP", False),
    ("03", "GATEWAY", True),
    ("04", "TARGET", False),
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

# 2. 레인 배경 및 라벨
lanes = [
    ("A · COST", "비효율 경로", BAD),
    ("B · S3 EP", "S3 절감", ACC),
    ("C · CDN", "외부 절감", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 모든 수평 화살표 동일 길이 52px)
arrows = [
    # Lane 0: 비효율 경로 (A1 -> A2 -> A3)
    (0, 0, 1, "A1", BAD, "bad", 1.4, None),
    (0, 1, 2, "A2", BAD, "bad", 1.4, None),
    (0, 2, 3, "A3", BAD, "bad", 1.4, None),
    # Lane 1: S3 절감 경로 (B1 -> B2(Focal) -> B3)
    (1, 0, 1, "B1", OK, "ok", 1.4, None),
    (1, 1, 2, "B2", ACC, "acc", 1.8, "$0 EP"),
    (1, 2, 3, "B3", OK, "ok", 1.4, None),
    # Lane 2: 외부 전송 절감 경로 (C1 -> C2 -> C3)
    (2, 0, 1, "C1", INFO, "info", 1.4, None),
    (2, 1, 2, "C2", OK, "ok", 1.4, None),
    (2, 2, 3, "C3", OK, "ok", 1.4, None),
]
for k, j1, j2, lbl, col, mk, sw, sub in arrows:
    x1, _, w1, _ = node_rect(k, j1)
    x2, _, _, _ = node_rect(k, j2)
    cy = lane_cy(k)
    d.arrow([(x1 + w1, cy), (x2, cy)], col, mk, sw)
    mx = (x1 + w1 + x2) // 2
    d.t(mx, cy - 12, lbl, 11, col, MONO, "middle", 700)
    if sub:
        d.t(mx, cy + 20, sub, 11, col, MONO, "middle", 700)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 비효율 경로 (과금 누적)
    (0, 0, "시작: App Pod", "Private (AZ-a)", "기본 라우트", False, BAD),
    (0, 1, "Cross-AZ 전송", "AZ-a → AZ-b", "$0.01/GB × 2", False, BAD),
    (0, 2, "NAT Gateway", "시간 $0.045", "처리 $0.045/GB", False, BAD),
    (0, 3, "S3 · 외부 Egress", "동일 리전 S3·외부", "외부 $0.09/GB", False, BAD),
    # Lane 1: S3 절감 경로 (Gateway VPC Endpoint = Focal)
    (1, 0, "시작: App Pod", "Private (AZ-a)", "최적화 라우트", False, OK),
    (1, 1, "동일 AZ 라우팅", "AZ-a 내부 처리", "AZ 전송 $0", False, OK),
    (1, 2, "Gateway Endpoint", "VPC 라우트 직결", "시간·GB $0", True, ACC),
    (1, 3, "Amazon S3", "AWS 내부 백본", "전송비 $0", False, OK),
    # Lane 2: 외부 전송 절감 경로 (CloudFront 캐시 오프로드)
    (2, 0, "시작: S3·ALB 원본", "리전 내부 Origin", "정적·API 응답", False, INFO),
    (2, 1, "오리진 페치", "AWS 내부 백본", "원본→CF $0", False, OK),
    (2, 2, "CloudFront 캐시", "엣지 오프로드", "월 1TB 무료", False, OK),
    (2, 3, "외부 사용자", "북미·유럽 기준", "초과 $0.085/GB", False, OK),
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

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 11
    s2_col = BAD if col == BAD else (ACC if focal else (OK if col == OK else MUTED))
    d.t(cx, y + 70, l2, s2_sz, s2_col, KR if has_kr(l2) else MONO, "middle", 600 if col in (BAD, ACC, OK) else 400)

d.legend(
    LEG_Y,
    [
        ("과금 누적 경로", BAD),
        ("Gateway Endpoint(Focal)", ACC),
        ("동일 AZ·백본·CDN 절감", OK),
        ("리전 원본(Origin)", INFO),
    ],
)

out = ASSETS / "04-01.egress-paths.svg"
d.save(str(out))
print(f"wrote {out.name}")
