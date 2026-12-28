#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Linux 커널 Documentation/networking/ip-sysctl.rst (rp_filter · log_martians), net/ipv4/route.c
# 타입 스펙: type-swimlane
"""Netfilter 훅 레인과 라우팅 코드 레인을 나눠 Martian 검사와 rp_filter가 iptables -L 바깥에서 폐기되는 위치를 보인다."""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, BAD, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


def fit(txt, sz, avail, where=""):
    w = text_w(txt, sz)
    if w > avail:
        raise AssertionError(f"박스 넘침 {where}: '{txt}' 추정 {w:.0f}px > 가용 {avail}px")
    return txt


class SwimD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 그리는 스윔레인 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 76, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 40


W, H = 960, 628
LEG_Y = 580
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = SwimD(
    W,
    H,
    "ROUTING-LAYER DROPS · OUTSIDE THE IPTABLES VIEW",
    "iptables -L 에 안 보이는 두 검사 — Martian 과 rp_filter",
    "들어온 패킷은 PRE_ROUTING 훅을 지난 뒤 라우팅 코드로 넘어간다. 출발지 주소를 보는 Martian 검사와 "
    "rp_filter가 라우팅 코드 안에서 발화하므로, 여기서 버려진 패킷은 iptables 규칙 목록에 자국이 없다. "
    "Martian 검사는 기본 동작이고 rp_filter는 sysctl로 켜고 끈다. 기본 log_martians=0 상태에서는 커널 로그도 남지 않는다.",
    lead="버린 주체가 방화벽이 아니라 라우팅 코드입니다 — 규칙 목록에는 자국이 남지 않습니다",
)

# ── 레이아웃 공식 (4의 배수) ──────────────────────────────────
BX, BW = 20, 920
NW, NH_A, NH_B = 188, 76, 96
GAP = 40
X0 = BX + 24                                            # 44
CX = [X0 + NW // 2 + i * (NW + GAP) for i in range(4)]  # 138, 366, 594, 822

LANE_A = (104, 236)          # Netfilter 훅 (h=132)
LANE_B = (288, 444)          # 라우팅 코드 — focal (h=156, 레인 통로 52px)
CY_A, CY_B = 182, 376
CROSS_Y = 266                # 레인 사이 통로(236..288) 한가운데
DROP_Y, SINK_Y = 472, 516


def band(y0, y1, label, focal=False):
    d.box(BX, y0, BW, y1 - y0, PAPER2, RULE, 0.9, 8)
    if focal:
        d.o.append(f'<rect x="{BX}" y="{y0}" width="4" height="{y1 - y0}" rx="2" fill="{ACC}"/>')
    d.t(BX + 16, y0 + 22, label, 13, ACC if focal else MUTED, KR, "start", 600 if focal else 400)


band(*LANE_A, "Netfilter 훅 · iptables -L 안")
band(*LANE_B, "라우팅 코드 · iptables -L 밖", focal=True)


def node(cx, cy, h, title, sub, tag=None, c=RULE, tc=INK):
    x, y = cx - NW // 2, cy - h // 2
    d.box(x, y, NW, h, PAPER2, c, 1.1, 6)
    ty = cy - 20 if tag else cy - 8
    d.t(cx, ty, fit(title, 13, NW - 16, title), 13, tc, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, ty + 24, fit(sub, 13, NW - 16, sub), 13, MUTED, KR)
    if tag:
        d.t(cx, ty + 48, fit(tag, 13, NW - 16, tag), 13, MUTED, KR if has_kr(tag) else MONO)


node(CX[0], CY_A, NH_A, "PRE_ROUTING", "들어온 직후")
node(CX[1], CY_B, NH_B, "Martian 검사", "출발지 주소 자체", "기본 동작")
node(CX[2], CY_B, NH_B, "rp_filter", "되돌아갈 경로", "sysctl 로 켬", c=INFO, tc=INFO)
node(CX[3], CY_A, NH_A, "LOCAL_IN · FORWARD", "목적지에 따라 갈림")

# ── 레인을 가로지르는 두 걸음 ─────────────────────────────────
MID1 = (CX[0] + NW // 2 + CX[1] - NW // 2) // 2  # 252
MID2 = (CX[2] + NW // 2 + CX[3] - NW // 2) // 2  # 708
d.path(
    f"M {CX[0] + NW // 2 + 6} {CY_A} L {MID1} {CY_A} L {MID1} {CY_B} "
    f"L {CX[1] - NW // 2 - 10} {CY_B}",
    ACC,
    1.8,
    m="acc",
)
d.path(
    f"M {CX[2] + NW // 2 + 6} {CY_B} L {MID2} {CY_B} L {MID2} {CY_A} "
    f"L {CX[3] - NW // 2 - 10} {CY_A}",
    ACC,
    1.8,
    m="acc",
)
d.t(MID1 + 10, CROSS_Y, "훅 밖으로", 13, ACC, KR, "start", 600)
d.t(MID2 + 10, CROSS_Y, "훅 안으로", 13, ACC, KR, "start", 600)

# 레인 안의 한 걸음
d.path(f"M {CX[1] + NW // 2 + 6} {CY_B} L {CX[2] - NW // 2 - 10} {CY_B}", MUTED, 1.5, m="ar")

# ── 폐기 — 레인 밖으로 떨어짐 ─────────────────────────────────
for cx in (CX[1], CX[2]):
    d.path(f"M {cx} {CY_B + NH_B // 2} L {cx} {DROP_Y}", BAD, 1.6)
d.path(f"M {CX[1]} {DROP_Y} L {CX[2]} {DROP_Y}", BAD, 1.6)
SINK_X = (CX[1] + CX[2]) // 2  # 480
d.path(f"M {SINK_X} {DROP_Y} L {SINK_X} {SINK_Y - 18}", BAD, 1.6, m="bad")

TAG_W = 148
d.o.append(
    f'<rect x="{SINK_X - TAG_W // 2}" y="{SINK_Y - 14}" width="{TAG_W}" height="28" rx="5" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.1"/>'
)
d.t(SINK_X, SINK_Y + 5, "조용히 폐기", 13, BAD, KR, "middle", 600)
d.t(SINK_X, SINK_Y + 38, "iptables -L 자국 없음 · log_martians=0 기본", 13, MUTED, KR)

d.legend(
    LEG_Y,
    [
        ("iptables -L 에 안 보이는 자리", ACC),
        ("스위치로 켜고 끄는 검사", INFO),
        ("조용히 폐기", BAD),
    ],
)
d.save(str(BASE / "08-01.martian-rpfilter.svg"))
print("ok 08-01.martian-rpfilter.svg")
