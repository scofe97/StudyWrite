# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
# 01-01.throttling-decision — Pod CPU 지연 시 cpu.pressure(PSI)와 cpu.stat(nr_throttled)으로 원인을 가르는 분기 흐름
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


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
            x += int(lw) + 44


W, H = 920, 532
LEG_Y = 484
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "LINUX · KERNEL · 01-01 FLOWCHART",
    "PSI와 cpu.stat 기반 throttling 원인 분기",
    "Pod CPU 응답 지연이 관측될 때 cpu.pressure some avg10 과 nr_throttled 비율 두 조건으로 limits.cpu 부족, 노드 CPU 경합, 앱·IO 대기를 가르는 분기",
    lead="먼저 cpu.pressure 로 CPU 대기 여부를 가르고, 다음 cpu.stat 비율로 상한 부족과 노드 경합을 분리한다",
)

D1X, D1Y = 280, 224
D2X, D2Y = 280, 368
DRX, DRY = 148, 44

SX, SY, SW, SH = 164, 100, 232, 40

# Right result cards (all x=576, w=316, h=64)
C1Y = 192   # 다른 원인 (D1 NO)
C2Y = 296   # limits.cpu 부족 (D2 YES)
C3Y = 396   # 노드 CPU 경합 (D2 NO)
CX_CARD, CW_CARD, CH_CARD = 576, 316, 64

# 1. Orthogonal arrows BEFORE shapes
# Start -> D1
d.arrow([(D1X, SY + SH), (D1X, D1Y - DRY - 2)], INFO, "info", 1.5)
d.t(D1X + 12, SY + SH + 22, "1", 12, INFO, MONO, "start", 700)

# D1 -> NO (right) -> Card 1
d.arrow([(D1X + DRX, D1Y), (CX_CARD - 2, D1Y)], INFO, "info", 1.5)
d.t(D1X + DRX + 20, D1Y - 10, "2a NO", 12, INFO, MONO, "start", 700)

# D1 -> YES (down) -> D2
d.arrow([(D1X, D1Y + DRY), (D1X, D2Y - DRY - 2)], ACC, "acc", 1.6)
d.t(D1X + 12, (D1Y + DRY + D2Y - DRY) // 2 + 4, "2b YES", 12, ACC, MONO, "start", 700)

# D2 -> YES (right, elbow up to C2 center) -> Card 2
d.arrow([(D2X + DRX, D2Y), (508, D2Y), (508, C2Y + CH_CARD // 2), (CX_CARD - 2, C2Y + CH_CARD // 2)], BAD, "bad", 1.6)
d.t(520, C2Y + CH_CARD // 2 - 10, "3a YES", 12, BAD, MONO, "start", 700)

# D2 -> NO (down, elbow right to C3 center) -> Card 3
d.arrow([(D2X, D2Y + DRY), (D2X, C3Y + CH_CARD // 2), (CX_CARD - 2, C3Y + CH_CARD // 2)], WARN, "warn", 1.5)
d.t(448, C3Y + CH_CARD // 2 - 10, "3b NO", 12, WARN, MONO, "start", 700)


def diamond(cx, cy, rx, ry, tone, op="18", sw=1.4):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{tone}{op}" stroke="{tone}" stroke-width="{sw}"/>')


# 2. Shapes
# Start oval (rx=20)
d.tone(SX, SY, SW, SH, INFO, 20, "14", 1.3)
d.t(D1X, SY + 25, "시작: Pod CPU 응답 지연", 13, INFO, KR, "middle", 600)

# Diamond 1 (Focal: ACC)
diamond(D1X, D1Y, DRX, DRY, ACC, "18", 1.6)
d.t(D1X, D1Y - 4, "cpu.pressure some", 12, ACC, MONO, "middle", 700)
d.t(D1X, D1Y + 16, "avg10 > 30%?", 12, INK, MONO, "middle", 600)

# Diamond 2
diamond(D2X, D2Y, DRX, DRY, WARN, "14", 1.3)
d.t(D2X, D2Y - 4, "nr_throttled /", 12, WARN, MONO, "middle", 700)
d.t(D2X, D2Y + 16, "nr_periods > 5%?", 12, INK, MONO, "middle", 600)

# Result cards
d.tone(CX_CARD, C1Y, CW_CARD, CH_CARD, INFO, 6, "14", 1.2)
d.t(CX_CARD + CW_CARD // 2, C1Y + 26, "CPU 외 다른 원인", 14, INFO, KR, "middle", 600)
d.t(CX_CARD + CW_CARD // 2, C1Y + 48, "앱 스레드 lock · IO wait 점검", 13, MUTED, KR, "middle")

d.tone(CX_CARD, C2Y, CW_CARD, CH_CARD, BAD, 6, "14", 1.3)
d.t(CX_CARD + CW_CARD // 2, C2Y + 26, "limits.cpu(cpu.max) 부족", 14, BAD, KR, "middle", 600)
d.t(CX_CARD + CW_CARD // 2, C2Y + 48, "limits 상향 · 코어 추가 검토", 13, MUTED, KR, "middle")

d.tone(CX_CARD, C3Y, CW_CARD, CH_CARD, WARN, 6, "14", 1.2)
d.t(CX_CARD + CW_CARD // 2, C3Y + 26, "노드 전체 CPU 경합", 14, WARN, KR, "middle", 600)
d.t(CX_CARD + CW_CARD // 2, C3Y + 48, "HPA · 노드 스케일아웃 검토", 13, MUTED, KR, "middle")

d.legend(
    LEG_Y,
    [
        ("시작 · 비CPU 분기", INFO),
        ("핵심 PSI 판별", ACC),
        ("노드 경합 분기", WARN),
        ("상한 부족 확정", BAD),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-01.throttling-decision.svg")
d.save(out)
print("ok gen-01-01.throttling-decision")
