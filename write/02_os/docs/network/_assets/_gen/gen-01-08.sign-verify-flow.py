#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8032 §5.1.6–§5.1.7 (Ed25519 32B pk · 64B sig), RFC 8017 §8 (RSASSA-PSS), FIPS 180-4 (SHA-256 32B)
# 타입 스펙: type-data-flow
"""송신자가 메시지·nonce·exp를 SHA-256으로 압축해 개인키로 서명하고, 수신자가 공개키로 무결성·신원을 검증하거나 1비트 변조·재전송을 거부하는 흐름."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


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


# ── Parametric layout (§2 adapted to dark skin & 4px grid) ──────────────────
LABEL_COL_W = 112
STEP_SLOT_W = 152
RIGHT_PAD = 48
N_STEPS = 5
N_LANES = 3

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 920
HEADER_TOP = 104
LANE_TOP = 156
LANE_H = 80
NODE_W = 128
NODE_H = 64
LEG_Y = LANE_TOP + N_LANES * LANE_H + 16  # 412
H = LEG_Y + 44  # 456

assert W == 920 and H == 456
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2  # 188, 340, 492, 644, 796


def node_x(j):
    return step_cx(j) - NODE_W // 2  # 124, 276, 428, 580, 732


def lane_y_top(k):
    return LANE_TOP + k * LANE_H  # 156, 236, 316


def node_y(k):
    return lane_y_top(k) + 8  # 164, 244, 324


d = FlowD(
    W,
    H,
    "DIGITAL SIGNATURE · SIGN AND VERIFY DATA FLOW",
    "전자서명 생성과 공개키 검증 데이터 흐름",
    "ECDSA P-256 기준으로, 송신자가 메시지·nonce·exp를 SHA-256(32B)으로 압축한 뒤 개인키로 64B 서명(r,s)을 생성한다. "
    "수신자는 전달받은 서명과 메시지로 공개키 검증을 수행해 일치하면 무결성·신원을 승인(4a)하고, "
    "1비트 변조나 만료·재전송이 감지되면 거부(4b)한다.",
    lead="송신자가 개인키로 만든 64B 서명을 수신자가 공개키로 대조해 무결성·신원 검증과 변조·재전송 차단을 가릅니다",
)

# ── Lane backgrounds & hairlines ────────────────────────────────────────────
d.o.append(
    f'<rect x="12" y="{lane_y_top(0)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>'
)
d.o.append(
    f'<rect x="12" y="{lane_y_top(2)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>'
)
for k in range(N_LANES + 1):
    y = lane_y_top(k)
    d.line(12, y, W - 12, y, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP, LABEL_COL_W, LANE_TOP + N_LANES * LANE_H, RULE, 0.8)

# Start trigger (top-left of label col)
d.t(12, 96, "시작: 메시지 전송", 13, INFO, KR, "start", 600)

# ── Step header pills (1 focal step: 04 검증) ───────────────────────────────
STEPS = [
    ("01", "메시지", False),
    ("02", "해시", False),
    ("03", "서명", False),
    ("04", "검증", True),
    ("05", "판정", False),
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
    ("송신자", "SND"),
    ("수신자", "RCV"),
    ("차단", "REJ"),
]
for k, (nm, key) in enumerate(LANES):
    ym = lane_y_top(k) + LANE_H // 2
    d.t(62, ym - 2, nm, 13, INK, KR, "middle", 600)
    d.t(62, ym + 16, key, 11, MUTED, MONO, "middle")

# ── Arrows BEFORE node rects (z-order rule, orthogonal only) ───────────────
# 1: SND 0 -> SND 1
y0_mid = node_y(0) + NODE_H // 2  # 196
d.arrow([(node_x(0) + NODE_W, y0_mid), (node_x(1), y0_mid)], INFO, "info", 1.5)
d.t((node_x(0) + NODE_W + node_x(1)) // 2, y0_mid - 10, "1", 12, INFO, MONO, "middle", 700)

# 2: SND 1 -> SND 2
d.arrow([(node_x(1) + NODE_W, y0_mid), (node_x(2), y0_mid)], INFO, "info", 1.5)
d.t((node_x(1) + NODE_W + node_x(2)) // 2, y0_mid - 10, "2", 12, INFO, MONO, "middle", 700)

# 3: FOCAL cross-role handoff SND 2 -> RCV 3 (horizontal-first then vertical)
d.arrow(
    [(node_x(2) + NODE_W, y0_mid), (step_cx(3), y0_mid), (step_cx(3), node_y(1))],
    ACC,
    "acc",
    1.7,
)
d.t(step_cx(3) - 24, y0_mid - 12, "3 서명 64B", 13, ACC, KR, "middle", 600)

# 4a: RCV 3 -> RCV 4 (pass)
y1_mid = node_y(1) + NODE_H // 2  # 276
d.arrow([(node_x(3) + NODE_W, y1_mid), (node_x(4), y1_mid)], OK, "ok", 1.5)
d.t((node_x(3) + NODE_W + node_x(4)) // 2, y1_mid - 10, "4a", 12, OK, MONO, "middle", 700)

# 4b: RCV 3 -> REJ 4 (reject on tamper/replay)
y2_mid = node_y(2) + NODE_H // 2  # 356
d.arrow(
    [(step_cx(3), node_y(1) + NODE_H), (step_cx(3), y2_mid), (node_x(4), y2_mid)],
    BAD,
    "bad",
    1.5,
    dash="4 3",
)
d.t(step_cx(3) + 44, y2_mid - 10, "4b", 12, BAD, MONO, "middle", 700)

# ── Nodes (6 active cells; empty cells render nothing) ─────────────────────
NODES = [
    (0, 0, "메시지 조립", "msg+nonce+exp", INFO, False),
    (0, 1, "해시 압축", "SHA-256 (32B)", INFO, False),
    (0, 2, "개인키 서명", "sk → (r,s) 64B", INFO, False),
    (1, 3, "공개키 검증", "pk · 해시 · 만료", ACC, True),
    (1, 4, "인증 통과", "무결성 · 신원", OK, False),
    (2, 4, "서명 거부", "변조 · 재전송", BAD, False),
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
    ssz = 12 if has_kr(sub) else 11
    d.t(cx, y + 48, sub, ssz, MUTED, sfam, "middle")

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("서명 생성 경로", INFO),
        ("공개키 검증 (초점)", ACC),
        ("무결성 · 신원 통과", OK),
        ("변조 · 재전송 거부", BAD),
    ],
)

d.save("01-08.sign-verify-flow.svg")
