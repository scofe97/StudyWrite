#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Mitzenmacher (IEEE TPDS 2001, Power of Two Choices d=2), portal-tunnel/portal/discovery/mols.go·relaystate.go (꼬리 지연 압력 (p90-p50)/p50·격리 백오프 예시)
# 타입 스펙: type-data-flow
"""상단 트랙(A1~A4)의 전역 최저 RTT 단일 선택 쏠림과 하단 트랙(B1~B4)의 Power of Two Choices(d=2) 부하 분산·실패 격리 흐름을 대조한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class FlowD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 지원하는 데이터 흐름 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 36


# ── Parametric layout (§2, dark skin, 4px grid) ────────────────────────────
LABEL_COL_W = 104
STEP_SLOT_W = 164
RIGHT_PAD = 36
N_STEPS = 5
N_LANES = 3

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 960
HEADER_TOP = 112
LANE_TOP = 164
LANE_H = 88
NODE_W = 128
NODE_H = 64
LEG_Y = LANE_TOP + N_LANES * LANE_H + 20  # 448
H = LEG_Y + 44  # 492

assert W == 960 and H == 492
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2  # 186, 350, 514, 678, 842


def node_x(j):
    return step_cx(j) - NODE_W // 2  # 122, 286, 450, 614, 778


def lane_y_top(k):
    return LANE_TOP + k * LANE_H  # 164, 252, 340


def node_y(k):
    return lane_y_top(k) + 12  # 176, 264, 352


d = FlowD(
    W,
    H,
    "RELAY SELECTION · GLOBAL MIN RTT VS POWER OF TWO CHOICES",
    "전역 최저 RTT 쏠림과 P2C 분산 선택 비교",
    "상단 트랙(A1~A4)은 다수 클라이언트가 전역 최저 RTT(A: 12ms)만 고르면서 부하 비교 없이 릴레이 A로 몰려 과부하와 연쇄 재쏠림이 나는 흐름을 보인다. "
    "하단 트랙(B1~B4)은 Power of Two Choices로 무작위 후보 2개(d=2, A와 C)를 뽑아 RTT p90/p50과 큐 부하를 비교해 덜 혼잡한 C를 선택(B4a)하고, "
    "실패 시 격리·백오프 후 대체 릴레이 B로 전환(B4b)하는 분산 흐름을 보인다.",
    lead="전역 최저 RTT 단일 선택(A)은 쏠림과 연쇄 과부하를 부르고, 무작위 2개 비교(P2C)는 부하를 분산합니다",
)

# ── Lane backgrounds & dividers ─────────────────────────────────────────────
d.o.append(f'<rect x="12" y="{lane_y_top(0)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
d.o.append(f'<rect x="12" y="{lane_y_top(2)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
for k in range(N_LANES + 1):
    y = lane_y_top(k)
    if k == 1:
        d.line(12, y, W - 12, y, MUTED, 1.0, "6 4")
    else:
        d.line(12, y, W - 12, y, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP, LABEL_COL_W, LANE_TOP + N_LANES * LANE_H, RULE, 0.8)

# Start trigger
d.t(12, 102, "시작: 연결 요청", 13, INFO, KR, "start", 600)

# ── Step header pills (1 focal step: 03 비교) ────────────────────────────────
STEPS = [
    ("01", "후보 풀", False),
    ("02", "추출", False),
    ("03", "비교", True),
    ("04", "선택", False),
    ("05", "대응", False),
]
for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    if focal:
        d.o.append(
            f'<rect x="{cx - 18}" y="{HEADER_TOP}" width="36" height="18" rx="9" '
            f'fill="{ACC}28" stroke="{ACC}" stroke-width="1.1"/>'
        )
        d.t(cx, HEADER_TOP + 13, num, 11, ACC, MONO, "middle", 700)
        d.t(cx, HEADER_TOP + 36, lab, 13, ACC, KR, "middle", 600)
    else:
        d.o.append(
            f'<rect x="{cx - 18}" y="{HEADER_TOP}" width="36" height="18" rx="9" '
            f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9"/>'
        )
        d.t(cx, HEADER_TOP + 13, num, 11, INK, MONO, "middle", 600)
        d.t(cx, HEADER_TOP + 36, lab, 13, MUTED, KR, "middle", 600)

# ── Lane role labels ────────────────────────────────────────────────────────
LANES = [
    ("최저 RTT", "A"),
    ("P2C 분산", "B"),
    ("실패 전환", "F"),
]
for k, (nm, key) in enumerate(LANES):
    ym = lane_y_top(k) + LANE_H // 2
    d.t(58, ym - 2, nm, 13, INK, KR, "middle", 600)
    d.t(58, ym + 16, key, 11, MUTED, MONO, "middle")

# ── Arrows BEFORE node rects (z-order rule, orthogonal only) ───────────────
y0_mid = node_y(0) + NODE_H // 2  # 208
y1_mid = node_y(1) + NODE_H // 2  # 296
y2_mid = node_y(2) + NODE_H // 2  # 384

# Track A: A1..A4
for j, (lab, col, mk) in enumerate([("A1", WARN, "warn"), ("A2", WARN, "warn"), ("A3", BAD, "bad"), ("A4", BAD, "bad")]):
    x1, x2 = node_x(j) + NODE_W, node_x(j + 1)
    d.arrow([(x1, y0_mid), (x2, y0_mid)], col, mk, 1.5)
    d.t((x1 + x2) // 2, y0_mid - 10, lab, 11, col, MONO, "middle", 700)

# Track B: B1..B4a
for j, (lab, col, mk) in enumerate([("B1", INFO, "info"), ("B2", ACC, "acc"), ("B3", OK, "ok"), ("B4a", OK, "ok")]):
    x1, x2 = node_x(j) + NODE_W, node_x(j + 1)
    d.arrow([(x1, y1_mid), (x2, y1_mid)], col, mk, 1.6 if col == ACC else 1.5)
    d.t((x1 + x2) // 2, y1_mid - 10, lab, 11, col, MONO, "middle", 700)

# Track B Failover: B4b (Step 3 bottom -> Lane 2 Step 4 left)
d.arrow(
    [(step_cx(3), node_y(1) + NODE_H), (step_cx(3), y2_mid), (node_x(4), y2_mid)],
    WARN,
    "warn",
    1.5,
    dash="4 3",
)
d.t(step_cx(3) + 48, y2_mid - 10, "B4b 실패", 13, WARN, KR, "middle", 600)

# ── Nodes (11 active cells; empty cells in Lane 2 render nothing) ──────────
NODES = [
    # Track A (global min RTT herding)
    (0, 0, "다수 요청", "전역 RTT 조회", INFO, False),
    (0, 1, "최저 1위 A", "A: 12ms", WARN, False),
    (0, 2, "비교 생략", "전원 A 집중", WARN, False),
    (0, 3, "A 과부하", "큐·지연 폭증", BAD, False),
    (0, 4, "연쇄 쏠림", "차순위 붕괴", BAD, False),
    # Track B (P2C randomized choice + pressure + failover)
    (1, 0, "후보 A·B·C", "무작위 대상", INFO, False),
    (1, 1, "2개 추출", "d=2 (A·C)", INFO, False),
    (1, 2, "부하 비교", "RTT p90/p50", ACC, True),
    (1, 3, "덜 혼잡 선택", "C (24ms)", OK, False),
    (1, 4, "균등 분산", "지연 억제", OK, False),
    # Track B Failover
    (2, 4, "격리·백오프", "대체 B 전환", WARN, False),
]
for k, j, title, sub, col, focal in NODES:
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.6)
        d.t(cx, y + 26, title, 13, ACC, KR, "middle", 600)
    else:
        d.tone(x, y, NODE_W, NODE_H, col, r=6, op="12", sw=1.1)
        d.t(cx, y + 26, title, 13, INK, KR, "middle", 600)
    sfam = KR if has_kr(sub) else MONO
    ssz = 13 if has_kr(sub) else 11
    d.t(cx, y + 48, sub, ssz, MUTED, sfam, "middle")

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("탐색 · 추출", INFO),
        ("P2C 비교 (초점)", ACC),
        ("부하 분산 유지", OK),
        ("편중 · 실패 격리", WARN),
        ("쏠림 · 연쇄 과부하", BAD),
    ],
)

d.save("07-03.p2c-relay-selection.svg")
print("ok 07-03.p2c-relay-selection.svg")
