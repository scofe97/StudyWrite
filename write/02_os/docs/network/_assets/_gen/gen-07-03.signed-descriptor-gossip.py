#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: I2P Network Database (RouterInfo/LeaseSet 서명 검증·만료), portal-tunnel/portal/discovery/relayset.go (롤백 앵커·동시각 상충 거부 예시)
# 타입 스펙: type-flowchart
"""가십으로 수신한 Signed Descriptor를 서명 검증, 만료 시각, 롤백 앵커, 동시각 상충 순서로 걸러 수락·전파하거나 거부하는 판단 흐름도."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class FlowChartD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 그리는 플로차트 렌더러."""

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


def diamond(d, cx, cy, hw, hh, c, op="14", sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')


W, H = 900, 660
LEG_Y = 612
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = FlowChartD(
    W,
    H,
    "SIGNED DESCRIPTOR · GOSSIP VERIFICATION FLOW",
    "서명 디스크립터 가십 검증 갈림길",
    "가십으로 수신한 Signed Descriptor를 1단계 공개키 서명 검증(불일치 시 위조 거부), "
    "2단계 만료 시각 확인(만료 시 거부), 3단계 기존 앵커 seq=42 대비 구버전 판별(seq<42 시 롤백 거부), "
    "4단계 동일 시퀀스 내용 상충 확인(상충 시 충돌 거부·이상 기록) 순서로 걸러 최신 seq=43만 수락·전파하는 판단 흐름도.",
    lead="서명·만료·롤백 앵커(seq=42)·동시각 상충 네 관문을 순서대로 통과한 최신 디스크립터(seq=43)만 수락합니다",
)

# 열 좌표 (모두 4의 배수)
LX, LW = 24, 188             # 왼쪽: 단계 입력·기준 값 (x=24..212)
DCX, DHW, DHH = 380, 92, 30  # 중앙: 판단 다이아몬드 (x=288..472, h=60)
RX, RW = 576, 300            # 오른쪽: 거부 결과 상자 (x=576..876)
BOX_H = 60

# 열 헤더
d.t(LX + LW // 2, 152, "입력 · 기준 값", 13, MUTED, KR, "middle", 600)
d.t(RX + RW // 2, 152, "거부 분기 · 조치", 13, MUTED, KR, "middle", 600)

# 시작 Oval (rx=18)
START_Y, START_H = 100, 36
d.box(DCX - 88, START_Y, 176, START_H, PAPER2, RULE, 1.1, r=18)
d.t(DCX, START_Y + 23, "시작: 가십 수신", 13, INK, KR, "middle", 600)

ROWS = [
    {
        "in1": "sig · pk=0xA1",
        "in2": "정규화 바이트",
        "q": "1 서명 일치?",
        "q_col": INFO,
        "fail_lab": "아니오",
        "pass_lab": "예",
        "fail_col": BAD,
        "fail_mk": "bad",
        "f1": "서명 거부",
        "f2": "위조 패킷 차단",
    },
    {
        "in1": "now < exp",
        "in2": "만료 시각 대조",
        "q": "2 만료 전?",
        "q_col": INFO,
        "fail_lab": "아니오",
        "pass_lab": "예",
        "fail_col": WARN,
        "fail_mk": "warn",
        "f1": "만료 거부",
        "f2": "유효 시각 초과",
    },
    {
        "in1": "앵커 seq=42",
        "in2": "기억 기한 내",
        "q": "3 seq < 42?",
        "q_col": ACC,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "fail_col": BAD,
        "fail_mk": "bad",
        "f1": "롤백 거부",
        "f2": "구버전 재생 차단",
    },
    {
        "in1": "seq=42 해시",
        "in2": "내용 상충 대조",
        "q": "4 내용 상충?",
        "q_col": INFO,
        "fail_lab": "예",
        "pass_lab": "아니오",
        "fail_col": WARN,
        "fail_mk": "warn",
        "f1": "충돌 거부",
        "f2": "기존 보존 · 이상 기록",
    },
]

Y0 = 172
STRIDE = 96

# 시작 -> 1번 다이아몬드
d.arrow([(DCX, START_Y + START_H), (DCX, Y0 - 4)], OK, "ok", sw=1.5)

for i, row in enumerate(ROWS):
    top = Y0 + i * STRIDE
    cy = top + DHH  # 202, 298, 394, 490
    bot = top + BOX_H

    # 왼쪽 기준값 상자
    d.tone(LX, top, LW, BOX_H, INFO, r=6, op="10", sw=1.0)
    is_mono = not any("가" <= ch <= "힣" for ch in row["in1"])
    d.t(LX + LW // 2, top + 24, row["in1"], 12 if is_mono else 13, INK, MONO if is_mono else KR, "middle", 600)
    d.t(LX + LW // 2, top + 46, row["in2"], 13, MUTED, KR, "middle")

    # 왼쪽 상자 -> 다이아몬드
    d.arrow([(LX + LW, cy), (DCX - DHW - 4, cy)], INFO, "info", sw=1.3, dash="4 3")

    # 중앙 다이아몬드 (3번 롤백 앵커 비교만 ACC focal)
    is_focal = row["q_col"] == ACC
    diamond(d, DCX, cy, DHW, DHH, row["q_col"], op="18" if is_focal else "12", sw=1.5 if is_focal else 1.2)
    d.t(DCX, cy + 5, row["q"], 13, ACC if is_focal else INK, KR, "middle", 600)

    # 오른쪽 거부 분기 화살표 + 결과 상자
    d.arrow([(DCX + DHW, cy), (RX - 4, cy)], row["fail_col"], row["fail_mk"], sw=1.5)
    d.t((DCX + DHW + RX) // 2, cy - 10, row["fail_lab"], 13, row["fail_col"], KR, "middle", 600)

    d.tone(RX, top, RW, BOX_H, row["fail_col"], r=6, op="12", sw=1.2)
    d.t(RX + 16, top + 24, row["f1"], 13, row["fail_col"], KR, "start", 600)
    d.t(RX + 16, top + 46, row["f2"], 13, MUTED, KR, "start")

    # 아래 통과 분기 화살표
    next_top = Y0 + (i + 1) * STRIDE if i < len(ROWS) - 1 else 556
    d.arrow([(DCX, bot), (DCX, next_top - 4)], OK, "ok", sw=1.5)
    d.t(DCX - 12, (bot + next_top) // 2 + 4, row["pass_lab"], 13, OK, KR, "end", 600)

# 종료 Oval (rx=18)
END_Y, END_H = 556, 36
d.tone(DCX - 108, END_Y, 216, END_H, OK, r=18, op="18", sw=1.4)
d.t(DCX, END_Y + 23, "수락 · 전파 (seq=42→43)", 13, OK, KR, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("입력 · 검증 관문", INFO),
        ("통과 · 수락 전파", OK),
        ("롤백 앵커 (초점)", ACC),
        ("만료 · 충돌 거부", WARN),
        ("위조 · 롤백 차단", BAD),
    ],
)

d.save("07-03.signed-descriptor-gossip.svg")
print("ok 07-03.signed-descriptor-gossip.svg")
