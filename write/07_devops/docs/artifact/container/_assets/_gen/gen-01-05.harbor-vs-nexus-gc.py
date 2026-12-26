# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 01-05.harbor-vs-nexus-gc — Harbor 2단계 vs Nexus 3단계 PV 공간 확보 절차 비교
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 48


W, H = 960, 428
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 PROCESS",
    "Harbor 와 Nexus 의 단계별 PV 용량 회수 절차",
    "Harbor 의 Tag Retention 과 GC 2단계, Nexus 의 Cleanup Policy 와 Delete unused manifests, Compact blob store 3단계 PV 공간 확보 절차 비교",
    lead="정책 정리만으로는 디스크가 줄지 않으며 실제 PV 공간은 디스크 회수 열에서 확보됩니다",
)

LANE_X, LANE_W = 16, 104
COL_X0, SLOT, CARD_W, CARD_H = 136, 220, 144, 68
STEP_Y = 96
LANE_Y0, LANE_STRIDE = 152, 104

STEPS = [
    ("1", "정책 정리", False),
    ("2", "미사용 표시", False),
    ("3", "디스크 회수", True),
    ("4", "공간 확보", False),
]

LANES = [
    ("Harbor", "2단계 회수"),
    ("Nexus 3", "3단계 Task"),
]


def col_x(c):
    return COL_X0 + SLOT * c


def col_cx(c):
    return col_x(c) + CARD_W // 2


def lane_y(r):
    return LANE_Y0 + LANE_STRIDE * r + 16


# 1. Lane dividers & alternating tint
for r in range(len(LANES)):
    y = LANE_Y0 + LANE_STRIDE * r
    if r % 2 == 0:
        d.o.append(f'<rect x="{LANE_X + LANE_W}" y="{y}" width="{W - LANE_X - LANE_W - 16}" height="{LANE_STRIDE}" fill="#F5F5F306"/>')
    d.line(LANE_X, y, W - 16, y, RULE, 0.8)
d.line(LANE_X, LANE_Y0 + len(LANES) * LANE_STRIDE, W - 16, LANE_Y0 + len(LANES) * LANE_STRIDE, RULE, 0.8)

# 2. Step header pills
for idx, (num, label, is_focal) in enumerate(STEPS):
    cx = col_cx(idx)
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 64, STEP_Y, 128, 28, fill, stroke, 1.4 if is_focal else 0.9, 14)
    d.t(cx, STEP_Y + 18, f"{num} · {label}", 13, ACC if is_focal else INK, KR, "middle", 600)

# 3. Lane labels
for r, (nm, sub) in enumerate(LANES):
    y = LANE_Y0 + LANE_STRIDE * r + 8
    d.box(LANE_X, y, LANE_W, LANE_STRIDE - 16, PAPER2, RULE, 0.9, 6)
    d.t(LANE_X + LANE_W // 2, y + 36, nm, 13, INK, MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, y + 58, sub, 13, MUTED, KR, "middle")

# 4. Arrows (z-order before nodes; horizontal same-lane only)
y0 = lane_y(0) + CARD_H // 2
y1 = lane_y(1) + CARD_H // 2

# Harbor: Col 0 -> Col 2 (skips separate step 2; untagged handled inside GC) -> Col 3
d.arrow([(col_x(0) + CARD_W, y0), (col_x(2) - 2, y0)], ACC, "acc", 1.5)
d.arrow([(col_x(2) + CARD_W, y0), (col_x(3) - 2, y0)], OK, "ok", 1.4)

# Nexus 3: Col 0 -> Col 1 -> Col 2 -> Col 3
d.arrow([(col_x(0) + CARD_W, y1), (col_x(1) - 2, y1)], INFO, "info", 1.4)
d.arrow([(col_x(1) + CARD_W, y1), (col_x(2) - 2, y1)], WARN, "warn", 1.4)
d.arrow([(col_x(2) + CARD_W, y1), (col_x(3) - 2, y1)], OK, "ok", 1.4)

# 5. Nodes (Col 1 in Harbor lane intentionally empty)
NODES = [
    (0, 0, "Tag Retention", "아티팩트 삭제", INFO, True),
    (0, 2, "Harbor GC", "untagged 전체 삭제", ACC, True),
    (0, 3, "PV 공간 확보", "최근 2시간분 남음", OK, False),
    (1, 0, "Cleanup Policy", "soft delete 표시", INFO, True),
    (1, 1, "Delete unused", "미사용 항목 표시", WARN, True),
    (1, 2, "Compact blob", ".bytes 영구 삭제", WARN, True),
    (1, 3, "PV 공간 확보", "디스크 여유 회복", OK, False),
]

for r, c, title, sub, tone, title_mono in NODES:
    x = col_x(c)
    y = lane_y(r)
    is_focal = tone == ACC
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.1)
    d.t(x + CARD_W // 2, y + 26, title, 13, tone, MONO if title_mono else KR, "middle", 600)
    d.t(x + CARD_W // 2, y + 49, sub, 13, INK if is_focal else MUTED, KR, "middle")

LEG_Y = 380
d.legend(
    LEG_Y,
    [
        ("보존·정리 정책", INFO),
        ("Harbor 일괄 GC", ACC),
        ("Nexus 2·3단계", WARN),
        ("PV 공간 확보", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.harbor-vs-nexus-gc.svg")
d.save(out_path)
print("ok gen-01-05.harbor-vs-nexus-gc")
