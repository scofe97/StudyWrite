#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Linux 커널 include/uapi/linux/netfilter.h (NF_ACCEPT..NF_REPEAT), net/ipv4/netfilter/ipt_REJECT.c, net/ipv4/netfilter/ipt_SYNPROXY.c, net/netfilter/core.c, net/netfilter/nfnetlink_queue.c
# 타입 스펙: type-layers
"""iptables 규칙 타깃 층과 Netfilter 커널 반환값 층의 비대칭(1:1 아님) 대응 구조를 보인다."""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


def fit(txt, sz, avail, where=""):
    w = text_w(txt, sz)
    if w > avail:
        raise AssertionError(f"박스 넘침 {where}: '{txt}' 추정 {w:.0f}px > 가용 {avail}px")
    return txt


class LayerD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 그리는 레이어 렌더러."""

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
            x += int(text_w(lab, 13)) + 36


W, H = 960, 596
LEG_Y = 548
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = LayerD(
    W,
    H,
    "NETFILTER VERDICT VS IPTABLES TARGET",
    "반환값과 타깃 — 이름이 같아도 층이 다르다",
    "위층은 iptables 규칙에 적는 타깃이고, 아래층은 커널 Netfilter 훅이 돌려주는 반환값이다. "
    "ACCEPT·NFQUEUE·DROP은 각각 NF_ACCEPT·NF_QUEUE·NF_DROP과 1:1 짝이지만, "
    "RETURN은 커널 반환값 없이 체인 흐름만 제어하고, REJECT는 ICMP 오류나 TCP RST 패킷을 먼저 보낸 뒤 "
    "NF_DROP으로 떨어진다. 아래층 NF_STOLEN은 -j SYNPROXY 등 콜백이 소유권을 가져갈 때 반환하고, "
    "NF_REPEAT는 대응 타깃 없이 NFQUEUE 유저공간 프로그램이 재주입 시 돌려준다.",
    lead="짝이 없는 쪽을 보면 두 층이 갈립니다 — RETURN 은 반환값이 없고 REJECT 는 알린 뒤 NF_DROP 으로 떨어집니다",
)

# ── 레이아웃 공식 (4의 배수, 좌우 패딩 20px 확보) ─────────────
BX, BW = 20, 920
HDR_DIV_X = 176                 # 좌측 층 헤더 영역(20..176)과 5칸 셀 영역(196..920) 경계
CW, CH = 132, 68
GAP = 16
X0 = 196                        # 196 + 5*132 + 4*16 = 920 (우측 밴드 내부 여백 20px)
CX = [X0 + CW // 2 + i * (CW + GAP) for i in range(5)]  # 262, 410, 558, 706, 854

TOP_BAND = (104, 260)           # h=156
BOT_BAND = (364, 520)           # h=156
TOP_CY = 166                    # cell y=132..200
BOT_CY = 426                    # cell y=392..460
CORR_Y = 312                    # REJECT 꺾임선 y (260..364 통로 한가운데)


def layer_band(y0, y1, idx_tag, name, sub):
    d.box(BX, y0, BW, y1 - y0, PAPER2, RULE, 0.9, 8)
    d.line(HDR_DIV_X, y0 + 16, HDR_DIV_X, y1 - 16, RULE, 0.8)
    d.t(BX + 16, y0 + 48, idx_tag, 11, MUTED, MONO, "start", 600)
    d.t(BX + 16, y0 + 74, name, 14, INK, KR, "start", 600)
    d.t(BX + 16, y0 + 98, sub, 13, MUTED, KR, "start")


layer_band(*TOP_BAND, "LAYER 1 · USER", "iptables 타깃", "규칙의 지시 문구")
layer_band(*BOT_BAND, "LAYER 2 · KERNEL", "커널 반환값", "훅 끝 최종 도장")

# ── 사상 화살표 (z-order: 셀보다 먼저, 좌측 헤더와 완전 분리) ──
Y_START = TOP_CY + CH // 2 + 4   # 204
Y_END = BOT_CY - CH // 2 - 4     # 388

# ACCEPT -> NF_ACCEPT, NFQUEUE -> NF_QUEUE (곧은 수직선)
d.path(f"M {CX[0]} {Y_START} L {CX[0]} {Y_END}", MUTED, 1.5, m="ar")
d.path(f"M {CX[1]} {Y_START} L {CX[1]} {Y_END}", MUTED, 1.5, m="ar")

# DROP -> NF_DROP (좌측 오프셋 -16), REJECT -> NF_DROP (우측 오프셋 +16, 32px 분리)
DROP_X = CX[2] - 16              # 542
REJ_DST_X = CX[2] + 16           # 574
d.path(f"M {DROP_X} {Y_START} L {DROP_X} {Y_END}", MUTED, 1.5, m="ar")
d.path(
    f"M {CX[3]} {Y_START} L {CX[3]} {CORR_Y} L {REJ_DST_X} {CORR_Y} L {REJ_DST_X} {Y_END}",
    ACC,
    1.6,
    m="acc",
    dash="5,4",
)


def cell(cx, cy, name, sub, c=None, focal=False):
    x, y = cx - CW // 2, cy - CH // 2
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc, sc = ACC, ACC
    else:
        d.box(x, y, CW, CH, PAPER2, c or RULE, 1.1, 6)
        tc, sc = (c or INK), MUTED
    d.t(cx, cy - 4, fit(name, 13, CW - 12, name), 13, tc, MONO, "middle", 600)
    d.t(cx, cy + 18, fit(sub, 13, CW - 12, sub), 13, sc, KR)


# 위층: iptables 타깃 (NFQUEUE를 DROP 왼쪽에 배치해 교차 0건)
cell(CX[0], TOP_CY, "ACCEPT", "통과")
cell(CX[1], TOP_CY, "NFQUEUE", "밖으로 넘김")
cell(CX[2], TOP_CY, "DROP", "말없이 버림")
cell(CX[3], TOP_CY, "REJECT", "알리고 버림", focal=True)
cell(CX[4], TOP_CY, "RETURN", "체인 흐름 제어", c=INFO)

# 아래층: 커널 Netfilter 반환값
cell(CX[0], BOT_CY, "NF_ACCEPT", "계속 진행", c=OK)
cell(CX[1], BOT_CY, "NF_QUEUE", "유저스페이스로")
cell(CX[2], BOT_CY, "NF_DROP", "폐기", c=BAD)
cell(CX[3], BOT_CY, "NF_STOLEN", "소유권 가져감")
cell(CX[4], BOT_CY, "NF_REPEAT", "NFQUEUE 재주입")

# 보조 라벨 (모든 라벨 13px · 명사구 · 선/상자와 충분한 여유)
d.t(CX[4], TOP_CY + CH // 2 + 34, "반환값 없음", 13, INFO, KR, "middle", 600)
d.t(CX[3] + 14, CORR_Y + 4, "ICMP 오류·RST 먼저 송신", 13, ACC, KR, "start", 600)
d.t(CX[3], BOT_CY + CH // 2 + 34, "-j SYNPROXY 등", 13, MUTED, KR)
d.t(CX[4], BOT_CY + CH // 2 + 34, "대응 타깃 없음", 13, MUTED, KR)

d.legend(
    LEG_Y,
    [
        ("1:1 아닌 타깃", ACC),
        ("반환값 없는 타깃", INFO),
        ("통과", OK),
        ("폐기", BAD),
    ],
)
d.save(str(BASE / "08-01.verdict-vs-target.svg"))
print("ok 08-01.verdict-vs-target.svg")
