#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Oracle JDK 21 JSSE Reference Guide(기동 시 1회 로드)·keytool(1), OpenSSL 3.5 openssl-verify(1), 사설 CA 이중 신뢰 무중단 교체 절차
# 타입 스펙: type-process
"""구 Root CA와 신 Root CA가 공존하는 이중 신뢰 구간을 3단계(선행 배포·인증서 교체 및 검증·구 CA 제거)로 실행하는 무중단 교체 절차를 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class ProcD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 지원하는 parametric 프로세스 렌더러."""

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


# ── Parametric layout (3-step x 3-lane, 4px grid) ──────────────────────────
LABEL_COL_W = 116
STEP_SLOT_W = 272
RIGHT_PAD = 28
N_STEPS = 3
N_LANES = 3

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 960
HEADER_TOP = 104
LANE_TOP = 156
LANE_H = 132
NODE_W = 232
NODE_H = 80
LEG_Y = LANE_TOP + N_LANES * LANE_H + 16  # 568
H = LEG_Y + 48  # 616

assert W == 960 and H == 616
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2  # 252, 524, 796


def node_x(j):
    return step_cx(j) - NODE_W // 2  # 136, 408, 680


def lane_y_top(k):
    return LANE_TOP + k * LANE_H  # 156, 288, 420


def node_y(k):
    return lane_y_top(k) + (LANE_H - NODE_H) // 2  # 182, 314, 446


d = ProcD(
    W,
    H,
    "ZERO-DOWNTIME CA ROTATION · DUAL-TRUST PROCESS",
    "발급 CA 무중단 교체 3단계 이중 신뢰 절차",
    "신뢰 저장소(TRUST), 서버·프록시(SRV), 검증·확인(CHK) 세 레인이 3단계로 발급 CA를 무중단 교체한다. "
    "1단계에서는 기존 서버 인증서를 유지한 채 모든 OS·레지스트리·JVM 신뢰 저장소에 새 Root CA를 선행 추가하고 JVM을 재기동해 Old CA + New CA 공존 상태를 만든다(1). "
    "2단계에서는 서버와 와일드카드 인증서를 새 CA 발급본으로 교체하고(2), openssl verify와 keytool -list로 체인과 전 클라이언트 전환을 검증한다. "
    "3단계에서는 전환 완료를 확인한 뒤 신뢰 저장소에서 Old CA를 제거해 New CA 단독 신뢰로 마무리한다(3).",
    lead="구 CA와 신 CA가 공존하는 이중 신뢰 구간을 먼저 연 뒤 서버 인증서를 교체하고 구 CA를 제거합니다",
)

# ── Lane backgrounds & hairlines ───────────────────────────────────────────
d.o.append(f'<rect x="12" y="{lane_y_top(0)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
d.o.append(f'<rect x="12" y="{lane_y_top(2)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
for k in range(N_LANES + 1):
    y = lane_y_top(k)
    d.line(12, y, W - 12, y, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP, LABEL_COL_W, LANE_TOP + N_LANES * LANE_H, RULE, 0.8)

# Start trigger
d.t(12, 96, "시작: 발급 CA 무중단 교체", 13, INFO, KR, "start", 600)

# ── Step header pills (1 focal step: 02 인증서 교체) ────────────────────────
STEPS = [
    ("01", "1단계 선행 배포", False),
    ("02", "2단계 체인 교체", True),
    ("03", "3단계 구 CA 제거", False),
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
    ("신뢰 저장소", "TRUST"),
    ("서버 · 프록시", "SRV"),
    ("검증 · 확인", "CHK"),
]
for k, (nm, key) in enumerate(LANES):
    ym = lane_y_top(k) + LANE_H // 2
    d.t(64, ym - 2, nm, 13, INK, KR, "middle", 600)
    d.t(64, ym + 16, key, 11, MUTED, MONO, "middle")

# ── Arrows BEFORE node rects (strictly orthogonal, single-bend / straight) ─
y0_mid = node_y(0) + NODE_H // 2  # 222
y1_mid = node_y(1) + NODE_H // 2  # 354
y2_mid = node_y(2) + NODE_H // 2  # 486

# 1 (focal-in): TRUST(0) -> SRV(1)
d.arrow(
    [(node_x(0) + NODE_W, y0_mid), (step_cx(1), y0_mid), (step_cx(1), node_y(1))],
    ACC,
    "acc",
    1.6,
)
d.t((node_x(0) + NODE_W + step_cx(1)) // 2, y0_mid - 10, "1 공존 완료", 13, ACC, KR, "middle", 600)

# trigger (same-lane): SRV(0) -> SRV(1) (40px horizontal)
d.arrow([(node_x(0) + NODE_W, y1_mid), (node_x(1), y1_mid)], MUTED, "ar", 1.3, dash="4 3")
d.t((node_x(0) + NODE_W + node_x(1)) // 2, y1_mid - 10, "교체", 13, MUTED, KR, "middle", 600)

# 2 (focal-out): SRV(1) -> CHK(1) (52px vertical; label sits between box bottom 394 and divider 420)
d.arrow([(step_cx(1), node_y(1) + NODE_H), (step_cx(1), node_y(2))], ACC, "acc", 1.6)
d.t(step_cx(1) + 14, 412, "2 체인 검증", 13, ACC, KR, "start", 600)

# 3 (normal/ok): CHK(1) -> TRUST(2)
d.arrow(
    [(node_x(1) + NODE_W, y2_mid), (step_cx(2), y2_mid), (step_cx(2), node_y(0) + NODE_H)],
    OK,
    "ok",
    1.5,
)
d.t((node_x(1) + NODE_W + step_cx(2)) // 2, y2_mid - 10, "3 전환 확인", 13, OK, KR, "middle", 600)

# ── Nodes (5 active cells; empty cells render nothing) ─────────────────────
# (lane, step, title, l1, l2, col, focal)
NODES = [
    (0, 0, "New CA 선행 추가", "Old CA + New CA", "JVM 1회 로드 → 재기동", INFO, False),
    (1, 0, "기존 인증서 유지", "Old CA chain", "기존 통신 무중단", None, False),
    (1, 1, "서버 · 와일드카드 교체", "New CA 발급 체인 적용", "이중 신뢰 구간 전환", ACC, True),
    (2, 1, "공존 · 체인 검증", "openssl verify · keytool -list", "전 클라이언트 전환 확인", WARN, False),
    (0, 2, "Old CA 제거 완료", "New CA only", "OS · 레지스트리 · JVM 정리", OK, False),
]
for k, j, title, l1, l2, col, focal in NODES:
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="1A", sw=1.6)
        d.t(cx, y + 24, title, 13, ACC, KR, "middle", 700)
    elif col is None:
        d.box(x, y, NODE_W, NODE_H, PAPER2, RULE, 1.0, 6)
        d.t(cx, y + 24, title, 13, INK, KR, "middle", 600)
    else:
        d.tone(x, y, NODE_W, NODE_H, col, r=6, op="12", sw=1.2)
        d.t(cx, y + 24, title, 13, col, KR, "middle", 600)
    f1 = KR if has_kr(l1) else MONO
    s1 = 13 if has_kr(l1) else 11
    f2 = KR if has_kr(l2) else MONO
    s2 = 13 if has_kr(l2) else 11
    d.t(cx, y + 48, l1, s1, INK, f1, "middle")
    d.t(cx, y + 68, l2, s2, MUTED, f2, "middle")

# ── Legend ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("1단계 선행 배포", INFO),
        ("2단계 체인 교체 (초점)", ACC),
        ("검증 체크포인트", WARN),
        ("3단계 구 CA 제거", OK),
    ],
)

d.save("01-05.ca-dual-trust-rotation.svg")
print("ok 01-05.ca-dual-trust-rotation.svg")
