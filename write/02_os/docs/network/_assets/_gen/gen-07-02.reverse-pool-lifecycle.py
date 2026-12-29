#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: 역방향 터널 사전 대기 연결 풀 패턴 (사전 대기 ready=2/2, 15s 0x00 하트비트, 첫 바이트 마커 0x02+16B 활성화 및 소비 후 보충)
# 타입 스펙: type-sequence
"""에이전트가 릴레이로 사전 대기 연결 2개(ready=2/2)를 열고, 유휴 하트비트 유지 후 외부 요청 소비(ready=1/2)와 백그라운드 보충(ready=2/2)을 수행하는 순서."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class SeqFlow(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·LOOP 프레임·활성화 바를 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, centers, y0=96, lane_w=224):
        self.LX = {}
        for (nm, sub), x in zip(names, centers):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 52, PAPER2, RULE, 1.0)
            self.t(x, y0 + 22, nm, 14, INK, KR, "middle", 600)
            self.t(x, y0 + 42, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 52
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}0F" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def pill(self, a, txt, y, c):
        x = self.LX[a]
        w = int(text_w(txt, 11)) + 20
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 11}" width="{w}" height="22" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 4, txt, 11, c, MONO, "middle", 600)

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        kr = has_kr(label)
        self.t(mx, y - 10, label, 13 if kr else 11, c, KR if kr else MONO, "middle", 600)
        if sub:
            skr = has_kr(sub)
            self.t(mx, y + 18, sub, 13 if skr else 11, MUTED, KR if skr else MONO)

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


W, H = 960, 772
LEG_Y = 724
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = SeqFlow(
    W,
    H,
    "REVERSE TUNNEL · PRE-WARMED CONNECTION POOL SEQUENCE",
    "역방향 터널 사전 대기 풀과 보충·하트비트",
    "NAT 뒤 터널 에이전트(10.0.1.10)가 공인 릴레이(198.51.100.50:443)로 사전 아웃바운드 연결 2개를 열어 "
    "ready=2/2 풀을 확보한다(1). 유휴 구간에서는 15초마다 0x00 하트비트로 NAT 타이머를 갱신한다(2). "
    "외부 클라이언트(192.0.2.20) 요청이 도착하면(3) 릴레이가 대기 연결 1개를 꺼내 ready=1/2로 줄이고 "
    "0x02+16B 활성화 프레임으로 스트림을 깨운다(4). 이어 양방향 브리지 응답(5)과 함께 에이전트가 백그라운드에서 "
    "새 연결 1개를 보충해 ready=2/2로 복구한다(6).",
    lead="사전 대기 연결 2개(ready=2/2)로 연결 수립 지연을 줄이고, 유휴 하트비트와 소비 후 즉시 보충으로 가용성을 유지합니다",
)

CENTERS = (160, 480, 800)
d.lanes(
    [
        ("터널 에이전트", "10.0.1.10 (NAT 뒤)"),
        ("공인 릴레이 · Pool", "198.51.100.50:443"),
        ("외부 클라이언트", "192.0.2.20"),
    ],
    CENTERS,
    y0=96,
    lane_w=224,
)
d.rails(708)

# 1. Pre-warmed pool setup
d.msg(
    "터널 에이전트",
    "공인 릴레이 · Pool",
    "1 사전 연결 ×2",
    188,
    INFO,
    "info",
    sub="아웃바운드 :443",
)
d.pill("공인 릴레이 · Pool", "ready=2/2", 228, OK)

# 2. LOOP fragment: Idle heartbeat
FX, FY, FW, FH = 44, 256, 552, 112
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="48" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 24, FY + 12, "LOOP", 8, MUTED, MONO, "middle", 600)
d.t(FX + 16, FY + 36, "[15s 주기]", 13, WARN, KR, "start", 600)

d.msg(
    "공인 릴레이 · Pool",
    "터널 에이전트",
    "2 하트비트 0x00",
    328,
    WARN,
    "warn",
    sub="NAT 타이머 갱신",
)

# 3. External request arrives
d.t(640, 396, "시작: 외부 HTTPS 요청", 13, INFO, KR, "middle", 600)
d.msg(
    "외부 클라이언트",
    "공인 릴레이 · Pool",
    "3 요청 도착 :443",
    436,
    INFO,
    "info",
    sub="SNI 라우팅",
)
d.pill("공인 릴레이 · Pool", "ready=1/2", 476, WARN)
d.act("공인 릴레이 · Pool", 500, 600)

# 4. FOCAL: Pool acquire & activation framing
d.msg(
    "공인 릴레이 · Pool",
    "터널 에이전트",
    "4 풀 소비 · 0x02+16B",
    528,
    ACC,
    "acc",
    sub="활성화 마커 · 토큰",
)
d.act("터널 에이전트", 520, 600)

# 5. Bidirectional bridge (response stream return)
d.msg(
    "터널 에이전트",
    "공인 릴레이 · Pool",
    "5 응답 전달",
    588,
    OK,
    "ok",
    dash="4 3",
)
d.msg(
    "공인 릴레이 · Pool",
    "외부 클라이언트",
    "5 양방향 브리지",
    588,
    OK,
    "ok",
    dash="4 3",
)

# 6. Background replenishment
d.msg(
    "터널 에이전트",
    "공인 릴레이 · Pool",
    "6 백그라운드 보충 +1",
    648,
    OK,
    "ok",
    sub="새 아웃바운드 연결",
)
d.pill("공인 릴레이 · Pool", "ready=2/2", 688, OK)

d.legend(
    LEG_Y,
    [
        ("사전 연결 · 요청", INFO),
        ("하트비트 · 소비", WARN),
        ("활성화 마커 (초점)", ACC),
        ("브리지 · 보충 완료", OK),
    ],
)

d.save("07-02.reverse-pool-lifecycle.svg")
