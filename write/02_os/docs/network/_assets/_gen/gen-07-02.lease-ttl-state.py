#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: 분산 임대(Lease + TTL)와 fail-closed 접근 통제·취소 전파 아키텍처 (TTL 갱신 시 스트림 보존, 만료·해제 시 브리지 즉시 취소 및 포트 유예)
# 타입 스펙: type-state
"""터널 임대(Lease)의 Pending(fail-closed 차단)→Active(TTL 갱신)→Expired/Unregister→Closed(취소 전파·자원 회수) 상태 전이."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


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


W, H = 960, 488
LEG_Y = 440
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = StateCanvas(
    W,
    H,
    "LEASE LIFECYCLE · TTL RENEWAL & FAIL-CLOSED ISOLATION",
    "터널 임대(Lease) TTL 수명주기와 장애 격리",
    "터널 등록 직후 Pending 상태는 fail-closed 원칙으로 외부 요청을 거부한다. 최신 인가 리비전을 통과하면(1) "
    "Active 상태(TTL=120s)로 전이되어 트래픽을 라우팅하며, 주기 Renew(2)는 기존 스트림을 유지한 채 TTL만 연장한다. "
    "갱신 누락으로 TTL이 만료되면(3) Expired 상태로 수거되고 DNS·바인딩을 정리한 뒤(5) Closed로 종료한다. "
    "명시적 Unregister나 정책 차단(4)은 즉시 Closed로 전이해 모든 활성 브리지를 취소하고 포트를 유예 보관한다.",
    lead="등록 직후 fail-closed 로 차단하고, Active 에서 Renew 로 유지하며, 만료·해제 시 브리지를 즉시 취소합니다",
)

SY, SH = 208, 64
SCY = SY + SH // 2  # 240

# Start dot -> Pending
start_dot(d, 32, SCY)
d.arrow([(38, SCY), (68, SCY)], INFO, "info", 1.5)
d.t(52, SCY - 12, "등록", 13, INFO, KR, "middle", 600)

# 1. Pending -> Active
d.arrow([(232, SCY), (324, SCY)], OK, "ok", 1.5)
d.t(278, SCY - 12, "1 인가 통과", 13, OK, KR, "middle", 600)
d.t(278, SCY + 20, "revision 확인", 13, MUTED, KR, "middle")

# 2. Active self-loop: Renew TTL (orthogonal ㄷ-loop above Active)
d.arrow([(384, SY), (384, 148), (448, 148), (448, SY - 4)], OK, "ok", 1.5)
d.t(416, 134, "2 Renew (+120s)", 13, OK, KR, "middle", 600)
d.t(416, 114, "스트림 유지", 13, MUTED, KR, "middle")

# 3. Active -> Expired
d.arrow([(504, SCY), (596, SCY)], WARN, "warn", 1.5)
d.t(550, SCY - 12, "3 TTL 만료", 13, WARN, KR, "middle", 600)
d.t(550, SCY + 20, "갱신 누락", 13, MUTED, KR, "middle")

# 5. Expired -> Closed
d.arrow([(720, SCY), (776, SCY)], BAD, "bad", 1.5)
d.t(748, SCY - 12, "5 정리", 13, BAD, KR, "middle", 600)

# 4. Active -> Closed (direct hard cut via bottom ㄷ-path)
d.arrow([(416, SY + SH), (416, 360), (836, 360), (836, SY + SH + 4)], BAD, "bad", 1.5)
d.t(626, 346, "4 Unregister · 차단", 13, BAD, KR, "middle", 600)
d.t(626, 382, "브리지 즉시 취소 · 포트 유예", 13, MUTED, KR, "middle")

# Pending -> fail-closed reject callout below Pending
d.arrow([(152, SY + SH), (152, 324)], WARN, "warn", 1.4, dash="4 3")
d.t(164, 304, "외부 요청", 13, WARN, KR, "start", 600)

d.tone(64, 328, 176, 52, WARN, r=8, op="10", sw=1.1)
d.t(152, 350, "fail-closed 거부", 13, WARN, KR, "middle", 600)
d.t(152, 370, "라우팅 차단", 13, MUTED, KR, "middle")

# State boxes (drawn after arrows)
d.tone(72, SY, 160, SH, WARN, r=8, op="14", sw=1.3)
d.t(152, SY + 26, "Pending", 13, WARN, MONO, "middle", 600)
d.t(152, SY + 48, "격리 대기", 13, MUTED, KR, "middle")

# FOCAL 1곳: Active
d.tone(328, SY, 176, SH, ACC, r=8, op="1C", sw=1.6)
d.t(416, SY + 26, "Active", 14, ACC, MONO, "middle", 700)
d.t(416, SY + 48, "TTL=120s 라우팅", 13, INK, KR, "middle")

d.tone(600, SY, 120, SH, WARN, r=8, op="14", sw=1.3)
d.t(660, SY + 26, "Expired", 13, WARN, MONO, "middle", 600)
d.t(660, SY + 48, "만료 · 수거", 13, MUTED, KR, "middle")

d.tone(780, SY, 112, SH, BAD, r=8, op="14", sw=1.4)
d.t(836, SY + 26, "Closed", 13, BAD, MONO, "middle", 600)
d.t(836, SY + 48, "자원 회수", 13, MUTED, KR, "middle")

# Closed -> End ringed dot
d.arrow([(892, SCY), (924, SCY)], BAD, "bad", 1.5)
end_ring(d, 936, SCY, BAD)

d.legend(
    LEG_Y,
    [
        ("등록 시작", INFO),
        ("인가 · Renew", OK),
        ("격리 · 만료", WARN),
        ("활성 임대 (초점)", ACC),
        ("취소 · 종료", BAD),
    ],
)

d.save("07-02.lease-ttl-state.svg")
