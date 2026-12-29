#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8555 §7.1.3(Order Objects) · §7.1.6(State Transitions for Order Objects, p.32) · §7.4(Finalize CSR)
# 타입 스펙: type-state
"""RFC 8555 ACME Order 상태 머신(pending -> ready -> processing -> valid / invalid) 전이 흐름."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class StateCanvas(D):
    """dd.py 무수정으로 13px 부제·범례를 지원하는 상태 머신 렌더러."""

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


def start_dot(d, cx, cy):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{INK}"/>')


def end_ring(d, cx, cy, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{c}" stroke-width="1.4"/>')
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{c}"/>')


W, H = 960, 480
LEG_Y = 432
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = StateCanvas(
    W,
    H,
    "RFC 8555 · ACME ORDER STATE MACHINE",
    "ACME Order 상태 전이와 발급 수명주기",
    "ACME Order는 POST newOrder로 pending 상태에서 시작한다. 모든 Authorization이 valid가 되면(1) "
    "ready로 전이하고, 클라이언트가 finalize URL에 CSR을 제출하면(2) processing으로 들어간다. "
    "CA가 인증서를 발급해 certificate URL을 채우면(3) valid로 완료된다. 어느 단계에서든 검증 실패·오류·주문 만료가 "
    "발생하면(4) invalid로 종료하며 새 Order를 생성해야 한다.",
    lead="모든 Authorization 충족 후 CSR을 제출해 발급을 완료하며, 실패·만료 시 invalid로 종료합니다",
)

# 시작 트리거
d.t(16, 124, "시작: POST newOrder", 13, INFO, KR, "start", 600)

SY, SH = 160, 64
SCY = SY + SH // 2  # 192
BW = 120
XS = [64, 296, 528, 760]  # stride = 232, gap = 112
CXS = [x + BW // 2 for x in XS]  # 124, 356, 588, 820

# 1. 화살표 먼저 (z-order)
# Start dot -> pending
start_dot(d, 20, SCY)
d.arrow([(26, SCY), (60, SCY)], INFO, "info", 1.5)

# 1. pending -> ready
d.arrow([(XS[0] + BW, SCY), (XS[1] - 4, SCY)], OK, "ok", 1.5)
d.t((XS[0] + BW + XS[1]) // 2, SCY - 14, "1 검증 통과", 13, OK, KR, "middle", 600)
d.t((XS[0] + BW + XS[1]) // 2, SCY + 22, "all authz valid", 11, MUTED, MONO, "middle")

# 2. ready -> processing
d.arrow([(XS[1] + BW, SCY), (XS[2] - 4, SCY)], INFO, "info", 1.5)
d.t((XS[1] + BW + XS[2]) // 2, SCY - 14, "2 finalize", 12, INFO, MONO, "middle", 600)
d.t((XS[1] + BW + XS[2]) // 2, SCY + 22, "CSR 제출", 13, MUTED, KR, "middle")

# 3. processing -> valid
d.arrow([(XS[2] + BW, SCY), (XS[3] - 4, SCY)], OK, "ok", 1.5)
d.t((XS[2] + BW + XS[3]) // 2, SCY - 14, "3 인증서 발급", 13, OK, KR, "middle", 600)
d.t((XS[2] + BW + XS[3]) // 2, SCY + 22, "cert URL 생성", 13, MUTED, KR, "middle")

# valid -> end ring
d.arrow([(XS[3] + BW, SCY), (924, SCY)], ACC, "acc", 1.5)
end_ring(d, 936, SCY, ACC)

# 4. 실패·만료·오류 버스 (pending / ready / processing -> invalid)
BUS_Y = 280
IY, IH = 328, 64
ICY = IY + IH // 2  # 360
IX, IW = CXS[2] - 74, 148  # 536..684, center 610

d.line(CXS[0], SY + SH, CXS[0], BUS_Y, BAD, 1.4)
d.line(CXS[1], SY + SH, CXS[1], BUS_Y, BAD, 1.4)
d.line(CXS[0], BUS_Y, CXS[2], BUS_Y, BAD, 1.4)
d.arrow([(CXS[2], SY + SH), (CXS[2], IY - 4)], BAD, "bad", 1.5)
d.t((CXS[0] + CXS[1]) // 2, BUS_Y + 24, "4 실패 · 만료 · 오류", 13, BAD, KR, "middle", 600)

# invalid -> end ring
d.arrow([(IX + IW, ICY), (IX + IW + 34, ICY)], BAD, "bad", 1.5)
end_ring(d, IX + IW + 46, ICY, BAD)

# 2. 상태 상자 (z-order: arrows 뒤)
d.tone(XS[0], SY, BW, SH, WARN, r=8, op="14", sw=1.3)
d.t(CXS[0], SY + 26, "pending", 13, WARN, MONO, "middle", 600)
d.t(CXS[0], SY + 48, "검증 대기", 13, MUTED, KR, "middle")

d.tone(XS[1], SY, BW, SH, INFO, r=8, op="14", sw=1.3)
d.t(CXS[1], SY + 26, "ready", 13, INFO, MONO, "middle", 600)
d.t(CXS[1], SY + 48, "CSR 대기", 13, MUTED, KR, "middle")

d.tone(XS[2], SY, BW, SH, WARN, r=8, op="14", sw=1.3)
d.t(CXS[2], SY + 26, "processing", 13, WARN, MONO, "middle", 600)
d.t(CXS[2], SY + 48, "CA 서명 중", 13, MUTED, KR, "middle")

# FOCAL 1곳: valid
d.tone(XS[3], SY, BW, SH, ACC, r=8, op="1C", sw=1.6)
d.t(CXS[3], SY + 26, "valid", 14, ACC, MONO, "middle", 700)
d.t(CXS[3], SY + 48, "발급 완료", 13, INK, KR, "middle")

# invalid 종료 상태
d.tone(IX, IY, IW, IH, BAD, r=8, op="14", sw=1.4)
d.t(CXS[2], IY + 26, "invalid", 13, BAD, MONO, "middle", 600)
d.t(CXS[2], IY + 48, "종료 · 재주문", 13, MUTED, KR, "middle")

d.legend(
    LEG_Y,
    [
        ("주문 · 제출", INFO),
        ("대기 · 처리", WARN),
        ("정상 전이", OK),
        ("발급 완료 (초점)", ACC),
        ("실패 · 만료", BAD),
    ],
)

d.save("01-06.acme-order-state.svg")
