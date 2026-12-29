#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8446 §7.5 (RFC 9846 §7.5) TLS-Exporter, RFC 9266 §2 tls-exporter 채널 바인딩 (32B EKM)
# 타입 스펙: type-data-flow
"""정상 단일 TLS 세션(Exporter 일치 0x9f2a == 0x9f2a)과 중간자 TLS 분할(불일치 0x9f2a != 0x41c8)을 상하 트랙으로 대조한다."""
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


W, H = 960, 588
LEG_Y = 544
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = FlowD(
    W,
    H,
    "TLS EXPORTER · SINGLE SESSION VS MITM SPLIT",
    "TLS Exporter 일치와 중간자 분할 적발 비교",
    "상단 트랙 A는 정상 단일 TLS 세션으로 중계자가 바이트만 전달해 양단이 동일한 Transcript와 exporter_secret에서 "
    "같은 예시값 0x9f2a == 0x9f2a를 유도한다. 하단 트랙 B는 중간자가 TLS를 세션 A와 세션 B로 분할 종단해 "
    "양단 Exporter 값이 0x9f2a != 0x41c8로 어긋나 MITM이 적발되는 흐름을 보인다.",
    lead="단일 세션은 양단 Exporter 값이 같고, 중간자가 TLS를 둘로 쪼개면 비밀이 갈라져 불일치가 드러납니다",
)

# 시작 트리거
d.t(16, 100, "시작: 양단 Exporter 호출", 13, INFO, KR, "start", 600)

# 4열 좌표 (공통 stride: w=188, gap=52 -> 32, 272, 512, 752; 우측 끝 940)
COLS = [32, 272, 512, 752]
CW, CH = 188, 112
assert COLS[3] + CW == 940

# 1. 상·하 트랙 구획 (z-order: tracks first)
TA_Y, TA_H = 120, 180
TB_Y, TB_H = 328, 180
d.track(16, TA_Y, 928, TA_H, "A · 정상 단일 TLS 세션", OK)
d.track(16, TB_Y, 928, TB_H, "B · 중간자 TLS 분할", BAD)

# 2. 직각 화살표 (z-order: arrows before nodes)
NA_Y = TA_Y + 44  # 164
NB_Y = TB_Y + 44  # 372
AY_MID = NA_Y + CH // 2  # 220
BY_MID = NB_Y + CH // 2  # 428

for i, (lab, col, mk) in enumerate([("A1", INFO, "info"), ("A2", OK, "ok"), ("A3", OK, "ok")]):
    x1 = COLS[i] + CW
    x2 = COLS[i + 1]
    d.arrow([(x1, AY_MID), (x2, AY_MID)], col, mk, 1.5)
    d.t((x1 + x2) / 2, AY_MID - 12, lab, 12, col, MONO, "middle", 700)

for i, (lab, col, mk) in enumerate([("B1", WARN, "warn"), ("B2", ACC, "acc"), ("B3", BAD, "bad")]):
    x1 = COLS[i] + CW
    x2 = COLS[i + 1]
    d.arrow([(x1, BY_MID), (x2, BY_MID)], col, mk, 1.5)
    d.t((x1 + x2) / 2, BY_MID - 12, lab, 12, col, MONO, "middle", 700)

# 3. 트랙 A 노드 (정상 단일 세션)
d.tone(COLS[0], NA_Y, CW, CH, INFO, r=6, op="12", sw=1.1)
d.t(COLS[0] + CW / 2, NA_Y + 26, "클라이언트", 13, INK, KR, "middle", 600)
d.t(COLS[0] + CW / 2, NA_Y + 56, "exporter_secret", 11, MUTED, MONO, "middle")
d.t(COLS[0] + CW / 2, NA_Y + 86, "0x9f2a…", 12, OK, MONO, "middle", 600)

d.box(COLS[1], NA_Y, CW, CH, PAPER2, RULE, 1.0)
d.t(COLS[1] + CW / 2, NA_Y + 26, "정직한 중계자", 13, INK, KR, "middle", 600)
d.t(COLS[1] + CW / 2, NA_Y + 56, "L4 바이트 전달", 13, MUTED, KR, "middle")
d.t(COLS[1] + CW / 2, NA_Y + 86, "단일 Transcript", 13, OK, KR, "middle", 600)

d.tone(COLS[2], NA_Y, CW, CH, INFO, r=6, op="12", sw=1.1)
d.t(COLS[2] + CW / 2, NA_Y + 26, "내부 종단자", 13, INK, KR, "middle", 600)
d.t(COLS[2] + CW / 2, NA_Y + 56, "exporter_secret", 11, MUTED, MONO, "middle")
d.t(COLS[2] + CW / 2, NA_Y + 86, "0x9f2a…", 12, OK, MONO, "middle", 600)

d.tone(COLS[3], NA_Y, CW, CH, OK, r=6, op="12", sw=1.2)
d.t(COLS[3] + CW / 2, NA_Y + 26, "Exporter 대조", 13, OK, KR, "middle", 600)
d.t(COLS[3] + CW / 2, NA_Y + 56, "0x9f2a == 0x9f2a", 11, INK, MONO, "middle", 600)
d.t(COLS[3] + CW / 2, NA_Y + 86, "단일 세션 일치", 13, OK, KR, "middle", 600)

# 4. 트랙 B 노드 (중간자 분할)
d.tone(COLS[0], NB_Y, CW, CH, WARN, r=6, op="12", sw=1.1)
d.t(COLS[0] + CW / 2, NB_Y + 26, "클라이언트", 13, INK, KR, "middle", 600)
d.t(COLS[0] + CW / 2, NB_Y + 56, "세션 A 비밀", 13, MUTED, KR, "middle")
d.t(COLS[0] + CW / 2, NB_Y + 86, "0x9f2a…", 12, WARN, MONO, "middle", 600)

# FOCAL 1곳: 중간자 TLS 분할
d.tone(COLS[1], NB_Y, CW, CH, ACC, r=6, op="1C", sw=1.6)
d.t(COLS[1] + CW / 2, NB_Y + 26, "중간자 (MITM)", 13, ACC, KR, "middle", 600)
d.t(COLS[1] + CW / 2, NB_Y + 56, "세션 A 종단", 13, INK, KR, "middle")
d.t(COLS[1] + CW / 2, NB_Y + 86, "세션 B 재연결", 13, ACC, KR, "middle", 600)

d.tone(COLS[2], NB_Y, CW, CH, WARN, r=6, op="12", sw=1.1)
d.t(COLS[2] + CW / 2, NB_Y + 26, "내부 종단자", 13, INK, KR, "middle", 600)
d.t(COLS[2] + CW / 2, NB_Y + 56, "세션 B 비밀", 13, MUTED, KR, "middle")
d.t(COLS[2] + CW / 2, NB_Y + 86, "0x41c8…", 12, BAD, MONO, "middle", 600)

d.tone(COLS[3], NB_Y, CW, CH, BAD, r=6, op="12", sw=1.2)
d.t(COLS[3] + CW / 2, NB_Y + 26, "Exporter 대조", 13, BAD, KR, "middle", 600)
d.t(COLS[3] + CW / 2, NB_Y + 56, "0x9f2a != 0x41c8", 11, INK, MONO, "middle", 600)
d.t(COLS[3] + CW / 2, NB_Y + 86, "MITM 적발", 13, BAD, KR, "middle", 600)

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("단일 세션 양단", INFO),
        ("일치 통과", OK),
        ("분리된 세션", WARN),
        ("TLS 분할 (초점)", ACC),
        ("불일치 · 적발", BAD),
    ],
)

d.save("01-07.exporter-mitm-detect.svg")
