#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 3개 레인(원본 데이터셋 · 스냅샷 참조 · 물리 블록)과 3개 시점 단계(01 t1 스냅샷 생성 · 02 t2 원본 변경 [focal] · 03 t3 롤백 복원)를 파라메트릭 격자(한글 13px 가독성 확장)로 배치해 같은 객체의 포인터·블록 상태 변화(B1·B2 공유 → CoW B2' 신규 기록과 USED 증가 → zfs rollback 복원)를 대조하는 데이터 흐름 도식.
"""ZFS CoW 스냅샷 블록 공유·분기·롤백 3국면 데이터 흐름 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ZfsFlow13(D):
    """한글 13px 가독성과 레인·단계 파라메트릭 격자 규약을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def step_hdr(self, cx, y, num, label, focal=False):
        c = ACC if focal else INFO
        op = "24" if focal else "16"
        self.o.append(
            f'<rect x="{cx - 20}" y="{y}" width="40" height="20" rx="10" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(cx, y + 14, num, 11, c, MONO, "middle", 700)
        self.t(cx, y + 38, label, 13, ACC if focal else INK, KR, "middle", 700)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK if c == INFO else c
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def block_card(self, x, y, w, h, blocks, caption, c=INFO, focal=False):
        """물리 블록 레인 전용 카드: 상단에 블록 칩(B1·B2·B2'), 하단에 상태 캡션."""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
        n = len(blocks)
        bw = 48
        gap = 8
        total_w = n * bw + (n - 1) * gap
        bx0 = x + (w - total_w) // 2
        by = y + 12
        for i, (name, bc, dashed) in enumerate(blocks):
            bx = bx0 + i * (bw + gap)
            ds = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{bx}" y="{by}" width="{bw}" height="24" rx="5" '
                f'fill="{bc}22" stroke="{bc}" stroke-width="1.1"{ds}/>'
            )
            self.t(bx + bw // 2, by + 16, name, 12, bc, MONO, "middle", 700)
        self.t(x + w // 2, y + h - 12, caption, 13, ACC if focal else MUTED, KR, "middle", 600 if focal else 400)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라메트릭 격자 (한글 13px 스케일, 모든 좌표·간격은 4의 배수) ────────────
LABEL_COL_W = 152
STEP_SLOT_W = 248
RIGHT_PAD = 24
N_STEPS = 3
N_LANES = 3

HEADER_Y = 96
HEADER_H = 52
LANE_H = 112
LEG_GAP = 24
LEG_H = 52

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD   # 152 + 744 + 24 = 920
LANE_TOP_0 = HEADER_Y + HEADER_H                      # 148
LEG_Y = LANE_TOP_0 + N_LANES * LANE_H + LEG_GAP       # 148 + 336 + 24 = 508
H = LEG_Y + LEG_H                                     # 560
assert W <= 1000 and W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16

NODE_W = 184   # 카드 간 가로 간격 = 248 - 184 = 64px (라벨 마스크 여유 확보)
NODE_H = 68

def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2

def node_x(j):
    return step_cx(j) - NODE_W // 2

def lane_y_top(k):
    return LANE_TOP_0 + k * LANE_H

def lane_y_mid(k):
    return lane_y_top(k) + LANE_H // 2

def node_y(k):
    return lane_y_top(k) + (LANE_H - NODE_H) // 2

d = ZfsFlow13(
    W,
    H,
    "DATA FLOW · 03-02 §2",
    "CoW 스냅샷 블록 공유·분기·롤백 흐름",
    "원본 데이터셋(backup/ww1), 스냅샷(@251028-11), 물리 블록 세 레인에서 t1 스냅샷 생성(B1·B2 공유, USED=0), t2 원본 변경(B1 삭제·CoW 새 블록 B2' 기록과 USED 증가, 강조), t3 zfs rollback(B1·B2 복귀 및 B2' 해제) 흐름을 보이는 데이터 흐름 도식.",
    lead="시작: 스냅샷 생성(1) 뒤 원본 수정 시 CoW 새 블록이 갈라지고(2), 롤백(3)으로 포인터를 되돌립니다",
)

# ── 1. 배경 레인 줄무늬·구분선 (z-order: bg → arrows → nodes) ──────────────
for k in range(N_LANES):
    yt = lane_y_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, yt, W - 16, yt, RULE, 0.8)
d.line(16, LANE_TOP_0 + N_LANES * LANE_H, W - 16, LANE_TOP_0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP_0, LABEL_COL_W, LANE_TOP_0 + N_LANES * LANE_H, RULE, 0.8)

# 단계 헤더 (01 · 02 [focal] · 03)
steps = [
    ("01", "t1 스냅샷 생성", False),
    ("02", "t2 원본 변경", True),
    ("03", "t3 롤백 복원", False),
]
for j, (num, lab, focal) in enumerate(steps):
    d.step_hdr(step_cx(j), HEADER_Y, num, lab, focal=focal)

# 레인 라벨 (좌측 열)
lanes = [
    ("원본 데이터셋", "backup/ww1"),
    ("스냅샷 (RO)", "@251028-11"),
    ("물리 블록", "zpool CoW"),
]
for k, (l1, l2) in enumerate(lanes):
    ym = lane_y_mid(k)
    d.t(LABEL_COL_W // 2 + 8, ym - 4, l1, 13, INK, KR, "middle", 600)
    d.t(LABEL_COL_W // 2 + 8, ym + 16, l2, 11, MUTED, MONO, "middle", 400)

# ── 2. 직각 화살표 (nodes 보다 먼저 그림) ──────────────────────────────────
# 가로 전이 화살표: 같은 레인 안에서 t1→t2, t2→t3 (길이 62px 동일)
for k, col_a, mk_a, col_b, mk_b in [
    (0, WARN, "warn", OK, "ok"),
    (1, WARN, "warn", OK, "ok"),
    (2, ACC, "acc", OK, "ok"),
]:
    ym = lane_y_mid(k)
    x1_end = node_x(0) + NODE_W
    x2_beg = node_x(1)
    x2_end = node_x(1) + NODE_W
    x3_beg = node_x(2)
    d.arrow([(x1_end, ym), (x2_beg - 2, ym)], col_a, m=mk_a, sw=1.6 if col_a == ACC else 1.4)
    d.arrow([(x2_end, ym), (x3_beg - 2, ym)], col_b, m=mk_b, sw=1.4)

# 세로 참조·복원 화살표 (길이 42px 동일)
# t1: ORG → SNP (스냅샷 포인터 복제), SNP → BLK (공유 블록 참조)
d.arrow([(step_cx(0), node_y(0) + NODE_H), (step_cx(0), node_y(1) - 2)], INFO, m="info", sw=1.3, dash="4 3")
d.arrow([(step_cx(0), node_y(1) + NODE_H), (step_cx(0), node_y(2) - 2)], INFO, m="info", sw=1.3)
# t2: ORG 와 SNP 가 분기됨(연결 끊김), SNP → BLK (B1·옛 B2 고정 점유)
d.arrow([(step_cx(1), node_y(1) + NODE_H), (step_cx(1), node_y(2) - 2)], WARN, m="warn", sw=1.3)
# t3: SNP → ORG (상향 점선: zfs rollback 복원), SNP → BLK (B1·B2 유지)
d.arrow([(step_cx(2), node_y(1)), (step_cx(2), node_y(0) + NODE_H + 2)], OK, m="ok", sw=1.4, dash="4 3")
d.arrow([(step_cx(2), node_y(1) + NODE_H), (step_cx(2), node_y(2) - 2)], OK, m="ok", sw=1.3)

# 유일한 강조 화살표 라벨 (accent 화살표 1곳에만 라벨, 64px 간격 안에 여유롭게 배치)
fmx = (node_x(0) + NODE_W + node_x(1)) // 2
fmy = lane_y_mid(2) - 18
d.t(fmx, fmy, "2 CoW", 12, ACC, MONO, "middle", 700)

# ── 3. 노드 배치 (같은 객체 3시점 비교) ─────────────────────────────────────
# Lane 0: 원본 데이터셋
d.node(node_x(0), node_y(0), NODE_W, NODE_H, "B1 · B2 참조", "before · hosts", c=INFO)
d.node(node_x(1), node_y(0), NODE_W, NODE_H, "B2' 참조", "B1 삭제", c=WARN)
d.node(node_x(2), node_y(0), NODE_W, NODE_H, "B1 · B2 복귀", "before · hosts", c=OK)

# Lane 1: 스냅샷 (읽기 전용)
d.node(node_x(0), node_y(1), NODE_W, NODE_H, "B1 · B2 공유", "USED=0 · REFER", c=INFO)
d.node(node_x(1), node_y(1), NODE_W, NODE_H, "B1 · 옛 B2 고정", "USED 증가", c=WARN)
d.node(node_x(2), node_y(1), NODE_W, NODE_H, "B1 · B2 유지", "USED=0 복원", c=OK)

# Lane 2: 물리 블록 (t2 가 유일한 focal 노드)
d.block_card(
    node_x(0), node_y(2), NODE_W, NODE_H,
    [("B1", INFO, False), ("B2", INFO, False)],
    "공유 블록", c=INFO, focal=False,
)
d.block_card(
    node_x(1), node_y(2), NODE_W, NODE_H,
    [("B1", WARN, False), ("B2", WARN, False), ("B2'", ACC, False)],
    "CoW B2' 추가", c=ACC, focal=True,
)
d.block_card(
    node_x(2), node_y(2), NODE_W, NODE_H,
    [("B1", OK, False), ("B2", OK, False), ("B2'", BAD, True)],
    "B2' 공간 해제", c=OK, focal=False,
)

# ── 4. 범례 (하단 여유 28px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("공유 상태 (t1)", INFO),
        ("원본 분기·점유 (t2)", WARN),
        ("CoW 신규 블록 (강조)", ACC),
        ("롤백 복원 (t3)", OK),
        ("해제 블록", BAD),
    ],
)

out = d.save("03-02.zfs-cow-snapshot-blocks.svg")
print("saved:", out)
