#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 9113 §5.1 (HTTP/2 on TCP), RFC 9000 §2.2·§12.3·§13.3 (QUIC independent stream delivery)
# 타입 스펙: type-data-flow
"""패킷 #2 손실 시 TCP+HTTP/2의 커널 HOL 블로킹과 QUIC의 스트림별 독립 전달을 상하 트랙으로 대조한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class FlowD(D):
    """dd.py 무수정으로 상하 비교 트랙·13px 한글 lead·legend를 그리는 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track(self, x, y, w, h, label, c):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 16, y + 24, label, 13, c, KR, "start", 600)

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


W, H = 960, 580
LEG_Y = 536
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = FlowD(
    W,
    H,
    "TRANSPORT HOL · TCP+HTTP/2 VS QUIC",
    "패킷 #2 손실 시 TCP+HTTP/2와 QUIC 비교",
    "상단 TCP+HTTP/2 트랙에서는 패킷 #2(Stream 1)가 손실되면 뒤따른 #3(Stream 3)과 #4(Stream 5)까지 "
    "커널 수신 버퍼에 억류되어 세 스트림이 모두 멈춘다. 하단 QUIC 트랙에서는 스트림별 오프셋으로 재조립해 "
    "Stream 4와 Stream 8을 즉시 앱에 전달하고 Stream 0만 유실 데이터의 재전송을 기다린다.",
    lead="TCP는 단일 바이트 스트림 순서를 지켜 모든 스트림을 세우지만 QUIC은 손실 스트림만 격리합니다",
)

# 시작 트리거
d.t(16, 100, "시작: 첫 스트림의 #2 손실", 13, BAD, KR, "start", 600)

# 4열 좌표 (공통 stride: w=188, gap=52 -> 32, 272, 512, 752; 우측 끝 940)
COLS = [32, 272, 512, 752]
CW = 188
CH = 112
assert COLS[3] + CW == 940

# 1. 상·하 트랙 구획 (z-order: zones first)
TA_Y, TA_H = 120, 176
TB_Y, TB_H = 324, 176
d.track(16, TA_Y, 928, TA_H, "A · TCP + HTTP/2 (단일 스트림)", BAD)
d.track(16, TB_Y, 928, TB_H, "B · QUIC / HTTP/3 (독립 스트림)", OK)

# 2. 직각 화살표 (z-order: arrows before nodes)
NA_Y = TA_Y + 44  # 164
NB_Y = TB_Y + 44  # 368
AY_MID = NA_Y + CH // 2  # 220
BY_MID = NB_Y + CH // 2  # 424

for i, (lab, col, mk) in enumerate([("A1", INFO, "info"), ("A2", BAD, "bad"), ("A3", BAD, "bad")]):
    x1 = COLS[i] + CW
    x2 = COLS[i + 1]
    d.arrow([(x1, AY_MID), (x2, AY_MID)], col, mk, 1.5)
    d.t((x1 + x2) / 2, AY_MID - 12, lab, 12, col, MONO, "middle", 700)

for i, (lab, col, mk) in enumerate([("B1", INFO, "info"), ("B2", ACC, "acc"), ("B3", OK, "ok")]):
    x1 = COLS[i] + CW
    x2 = COLS[i + 1]
    d.arrow([(x1, BY_MID), (x2, BY_MID)], col, mk, 1.5)
    d.t((x1 + x2) / 2, BY_MID - 12, lab, 12, col, MONO, "middle", 700)


def draw_pkt_stack(x, y, items):
    """상자 내부에 패킷 4개를 2×2 격자로 배치한다."""
    pw, ph = 78, 26
    gx, gy = 10, 8
    sx, sy = x + 11, y + 40
    for idx, (txt, col) in enumerate(items):
        px = sx + (idx % 2) * (pw + gx)
        py = sy + (idx // 2) * (ph + gy)
        d.o.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" '
            f'fill="{col}18" stroke="{col}" stroke-width="1.0"/>'
        )
        d.t(px + pw / 2, py + 17, txt, 11, col, MONO, "middle", 600)


# 3. 트랙 A 노드
d.box(COLS[0], NA_Y, CW, CH, PAPER2, RULE, 1.0)
d.t(COLS[0] + CW / 2, NA_Y + 24, "송신 세그먼트", 13, INK, KR, "middle", 600)
draw_pkt_stack(COLS[0], NA_Y, [("#1 S1", INFO), ("#2 S1", BAD), ("#3 S3", INFO), ("#4 S5", INFO)])

d.box(COLS[1], NA_Y, CW, CH, PAPER2, RULE, 1.0)
d.t(COLS[1] + CW / 2, NA_Y + 24, "네트워크 경로", 13, INK, KR, "middle", 600)
draw_pkt_stack(COLS[1], NA_Y, [("#1 OK", OK), ("#2 LOST", BAD), ("#3 OK", OK), ("#4 OK", OK)])

d.tone(COLS[2], NA_Y, CW, CH, BAD, r=6, op="12", sw=1.2)
d.t(COLS[2] + CW / 2, NA_Y + 24, "TCP 커널 버퍼", 13, BAD, KR, "middle", 600)
d.t(COLS[2] + CW / 2, NA_Y + 56, "#2 빈틈 대기", 13, BAD, KR, "middle", 600)
d.t(COLS[2] + CW / 2, NA_Y + 84, "#3·#4 억류", 13, MUTED, KR, "middle")

d.tone(COLS[3], NA_Y, CW, CH, BAD, r=6, op="12", sw=1.2)
d.t(COLS[3] + CW / 2, NA_Y + 24, "HTTP/2 앱", 13, BAD, KR, "middle", 600)
d.t(COLS[3] + CW / 2, NA_Y + 56, "S1 · S3 · S5", 12, INK, MONO, "middle", 600)
d.t(COLS[3] + CW / 2, NA_Y + 84, "전부 정지", 13, BAD, KR, "middle", 600)

# 4. 트랙 B 노드
d.box(COLS[0], NB_Y, CW, CH, PAPER2, RULE, 1.0)
d.t(COLS[0] + CW / 2, NB_Y + 24, "송신 QUIC 패킷", 13, INK, KR, "middle", 600)
draw_pkt_stack(COLS[0], NB_Y, [("#1 S0", INFO), ("#2 S0", BAD), ("#3 S4", INFO), ("#4 S8", INFO)])

d.box(COLS[1], NB_Y, CW, CH, PAPER2, RULE, 1.0)
d.t(COLS[1] + CW / 2, NB_Y + 24, "네트워크 경로", 13, INK, KR, "middle", 600)
draw_pkt_stack(COLS[1], NB_Y, [("#1 OK", OK), ("#2 LOST", BAD), ("#3 OK", OK), ("#4 OK", OK)])

# FOCAL 1곳
d.tone(COLS[2], NB_Y, CW, CH, ACC, r=6, op="16", sw=1.5)
d.t(COLS[2] + CW / 2, NB_Y + 24, "QUIC 재조립", 13, ACC, KR, "middle", 600)
d.t(COLS[2] + CW / 2, NB_Y + 56, "S0: 데이터 재전송 대기", 13, WARN, KR, "middle")
d.t(COLS[2] + CW / 2, NB_Y + 84, "S4·S8 오프셋 연속", 13, OK, KR, "middle", 600)

d.tone(COLS[3], NB_Y, CW, CH, OK, r=6, op="12", sw=1.2)
d.t(COLS[3] + CW / 2, NB_Y + 24, "HTTP/3 앱", 13, OK, KR, "middle", 600)
d.t(COLS[3] + CW / 2, NB_Y + 56, "S4·S8 즉시 전달", 13, OK, KR, "middle", 600)
d.t(COLS[3] + CW / 2, NB_Y + 84, "S0만 격리", 13, WARN, KR, "middle")

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("정상 패킷", INFO),
        ("유실 · HOL 정지", BAD),
        ("독립 재조립 (초점)", ACC),
        ("즉시 전달", OK),
        ("S0 격리 대기", WARN),
    ],
)

d.save("04-02.tcp-vs-quic-hol.svg")
