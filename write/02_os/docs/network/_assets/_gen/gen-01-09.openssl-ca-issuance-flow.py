#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: OpenSSL 3.6.4 openssl-ca(1)·x509v3_config(5) 매뉴얼 및 로컬 실측(index.txt V 1001, serial 1001->1002, newcerts/1001.pem)
# 타입 스펙: type-data-flow
"""CSR과 openssl.cnf [server_cert] 프로파일이 openssl ca 서명 엔진을 거쳐 상태 DB(index.txt·serial·newcerts)를 갱신하고 fullchain.pem으로 조립되는 데이터 흐름."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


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


# ── Parametric layout (4-step x 3-lane, 4px grid) ──────────────────────────
LABEL_COL_W = 112
STEP_SLOT_W = 200
RIGHT_PAD = 32
N_STEPS = 4
N_LANES = 3

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 944
HEADER_TOP = 104
LANE_TOP = 156
LANE_H = 128
NODE_W = 160
NODE_H = 76
LEG_Y = LANE_TOP + N_LANES * LANE_H + 16  # 556
H = LEG_Y + 44  # 600

assert W == 944 and H == 600
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2  # 212, 412, 612, 812


def node_x(j):
    return step_cx(j) - NODE_W // 2  # 132, 332, 532, 732


def lane_y_top(k):
    return LANE_TOP + k * LANE_H  # 156, 284, 412


def node_y(k):
    return lane_y_top(k) + (LANE_H - NODE_H) // 2  # 182, 310, 438


d = FlowD(
    W,
    H,
    "OPENSSL CA · ISSUANCE AND STATE DB DATA FLOW",
    "openssl ca 서명과 상태 DB 갱신 데이터 흐름",
    "요청자가 app.csr과 openssl.cnf [server_cert] 프로파일을 넘기면(1) "
    "openssl ca 서명 엔진이 intermediate.key와 정책으로 검증해 서명한다. "
    "서명과 동시에 상태 DB의 index.txt에 V 1001 행을 추가하고 serial을 1001에서 1002로 증가시키며 "
    "newcerts/1001.pem을 보관한다(2). 이어 발급된 app.crt가 출력되고(3), "
    "intermediate.crt를 뒤에 이어 붙여 프록시용 fullchain.pem을 조립한다(4).",
    lead="openssl ca는 서명과 함께 index.txt·serial·newcerts를 기록해 사후 폐기와 CRL 생성의 원장을 남깁니다",
)

# ── Lane backgrounds & hairlines ───────────────────────────────────────────
d.o.append(f'<rect x="12" y="{lane_y_top(0)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
d.o.append(f'<rect x="12" y="{lane_y_top(2)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
for k in range(N_LANES + 1):
    y = lane_y_top(k)
    d.line(12, y, W - 12, y, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP, LABEL_COL_W, LANE_TOP + N_LANES * LANE_H, RULE, 0.8)

# Start trigger
d.t(12, 96, "시작: openssl ca 실행", 13, INFO, KR, "start", 600)

# ── Step header pills (1 focal step: 02 CA 서명) ────────────────────────────
STEPS = [
    ("01", "입력 준비", False),
    ("02", "CA 서명", True),
    ("03", "원장 · 발급", False),
    ("04", "체인 조립", False),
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

# ── Lane role labels ───────────────────────────────────────────────────────
LANES = [
    ("입력 · 설정", "REQ"),
    ("CA · 원장", "CA"),
    ("산출물", "OUT"),
]
for k, (nm, key) in enumerate(LANES):
    ym = lane_y_top(k) + LANE_H // 2
    d.t(62, ym - 2, nm, 13, INK, KR, "middle", 600)
    d.t(62, ym + 16, key, 11, MUTED, MONO, "middle")

# ── Arrows BEFORE node rects (strictly orthogonal) ─────────────────────────
y0_mid = node_y(0) + NODE_H // 2  # 220
y1_mid = node_y(1) + NODE_H // 2  # 348
y2_mid = node_y(2) + NODE_H // 2  # 476

# 1: FOCAL cross-role handoff REQ(0) -> CA(1)
d.arrow(
    [(node_x(0) + NODE_W, y0_mid), (step_cx(1), y0_mid), (step_cx(1), node_y(1))],
    ACC,
    "acc",
    1.7,
)
d.t(step_cx(1) - 12, y0_mid - 14, "1 CSR · 프로파일", 13, ACC, KR, "middle", 600)

# 2: CA(1) -> CA(2) 상태 DB 갱신 (40px horizontal)
d.arrow([(node_x(1) + NODE_W, y1_mid), (node_x(2), y1_mid)], WARN, "warn", 1.5)
d.t((node_x(1) + NODE_W + node_x(2)) // 2, y1_mid - 12, "2", 12, WARN, MONO, "middle", 700)

# 3: CA(2) -> OUT(2) 발급 산출물 기록 (52px vertical; label sits cleanly below divider y=412)
d.arrow([(step_cx(2), node_y(1) + NODE_H), (step_cx(2), node_y(2))], OK, "ok", 1.5)
d.t(step_cx(2) + 16, 404, "3 발급", 13, OK, KR, "start", 600)

# 4: OUT(2) -> OUT(3) fullchain 결합 (40px horizontal)
d.arrow([(node_x(2) + NODE_W, y2_mid), (node_x(3), y2_mid)], OK, "ok", 1.5)
d.t((node_x(2) + NODE_W + node_x(3)) // 2, y2_mid - 12, "4", 12, OK, MONO, "middle", 700)

# ── Nodes (5 active cells; empty cells render nothing) ─────────────────────
NODES = [
    (0, 0, "CSR · 확장 프로파일", "app.csr", "[server_cert]", INFO, False),
    (1, 1, "openssl ca 서명", "중간 CA 키 · 정책 검사", "CA:FALSE · SAN 주입", ACC, True),
    (1, 2, "상태 DB 갱신", "index.txt V 1001", "serial 1001→1002", WARN, False),
    (2, 2, "리프 인증서 출력", "app.crt", "newcerts/1001.pem", OK, False),
    (2, 3, "fullchain 조립", "app.crt + 중간 CA", "→ fullchain.pem", OK, False),
]
for k, j, title, l1, l2, col, focal in NODES:
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="1A", sw=1.6)
        d.t(cx, y + 22, title, 13, ACC, KR, "middle", 700)
    else:
        d.tone(x, y, NODE_W, NODE_H, col, r=6, op="12", sw=1.2)
        d.t(cx, y + 22, title, 13, INK, KR, "middle", 600)
    f1 = KR if has_kr(l1) else MONO
    s1 = 13 if has_kr(l1) else 11
    f2 = KR if has_kr(l2) else MONO
    s2 = 13 if has_kr(l2) else 11
    d.t(cx, y + 44, l1, s1, INK if focal else MUTED, f1, "middle")
    d.t(cx, y + 64, l2, s2, MUTED, f2, "middle")

# ── Legend ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("입력 CSR · 설정", INFO),
        ("CA 서명 엔진 (초점)", ACC),
        ("상태 원장 갱신", WARN),
        ("인증서 · fullchain 산출", OK),
    ],
)

d.save("01-09.openssl-ca-issuance-flow.svg")
print("ok 01-09.openssl-ca-issuance-flow.svg")
