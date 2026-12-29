#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 4787 §4.1·§5 (EIM·APDM), RFC 5382 §4 (TCP NAT), RFC 8489 §14.2 (STUN XOR-MAPPED-ADDRESS), RFC 8656 §1 (TURN relay)
# 타입 스펙: type-architecture
"""사설망 A·NAT/방화벽·공인 STUN/릴레이·클라이언트 B 4개 존에서 EIM 홀펀칭 직접 도달(A1~A4)과 APDM 차단 후 역방향 릴레이(B1~B4) 대조."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


def zone_w(txt, sz):
    return sum(
        sz * 0.88 if "가" <= ch <= "힣" else (sz * 0.30 if ch in " .·:/-()" else sz * 0.56)
        for ch in str(txt)
    )


class ArchD(D):
    """dd.py 무수정으로 zone·13px 한글 lead·legend를 지원하는 아키텍처 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, label, size=13, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = has_kr(label)
        tw = int(zone_w(label, size)) + 16
        self.o.append(
            f'<rect x="{x + 12}" y="{y - int(size * 0.75)}" width="{tw}" '
            f'height="{int(size * 1.5)}" fill="{PAPER}"/>'
        )
        self.t(x + 20, y + int(size * 0.35), label, size, c, KR if kr else MONO, "start", 600)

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


W, H = 984, 624
LEG_Y = 580
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "NAT TRAVERSAL · HOLE PUNCHING VS REVERSE RELAY",
    "홀펀칭 직접 경로와 역방향 릴레이 비교",
    "사설망 A(10.0.1.10), NAT/방화벽(203.0.113.10), 공인 STUN/릴레이(198.51.100.50), 클라이언트 B(192.0.2.20) "
    "4개 존에서 상단(A1~A4)은 EIM NAT가 목적지와 무관하게 203.0.113.10:4001 매핑을 재사용해 STUN 탐지와 홀펀칭을 거쳐 "
    "피어 B(192.0.2.20:6000)와 직접 도달에 성공하는 흐름을 보인다. 하단(B1~B4)은 APDM(Symmetric) NAT가 "
    "목적지마다 외부 포트를 바꾸어(:4101 vs :4102) 직접 시도(B1)가 차단된 뒤, 에이전트 A가 릴레이 :443으로 "
    "먼저 연 아웃바운드 연결(B2) 위로 클라이언트 B의 요청(B3)을 역방향 전달(B4)하는 구조를 보인다.",
    lead="EIM NAT는 홀펀칭 뒤 직접 닿고, ICE 없는 클라이언트에는 아웃바운드 역방향 릴레이를 씁니다",
)

# ── 4 Vertical Zones spanning Track A & Track B ────────────────────────────
ZY, ZH = 112, 444
d.zone(16, ZY, 200, ZH, "사설망 A", size=13, c=MUTED)
d.zone(256, ZY, 208, ZH, "NAT · 방화벽", size=13, c=MUTED)
d.zone(504, ZY, 216, ZH, "STUN · 릴레이", size=13, c=MUTED)
d.zone(760, ZY, 208, ZH, "클라이언트 B", size=13, c=MUTED)

# Track Divider (y = 304)
d.line(16, 304, W - 16, 304, RULE, 1.0, "6 4")

# ── Track A: EIM 홀펀칭 직접 경로 (성공) ────────────────────────────────────
# Arrows first (behind boxes)
d.arrow([(204, 176), (268, 176)], INFO, "info", 1.5)
d.t(236, 162, "A1", 12, INFO, MONO, "middle", 700)

d.arrow([(448, 176), (516, 176)], INFO, "info", 1.5)
d.t(484, 162, "A2", 12, INFO, MONO, "middle", 700)

# Direct hole-punch path (B -> EIM NAT via lower orthogonal bypass under STUN)
d.arrow([(864, 224), (864, 272), (360, 272), (360, 228)], OK, "ok", 1.6)
d.t(612, 260, "A4 홀펀칭 뒤 직접 :4001", 13, OK, KR, "middle", 600)

# STUN -> EIM NAT -> Host A mapping response
d.arrow([(516, 200), (452, 200)], OK, "ok", 1.5, dash="4 3")
d.t(484, 218, "A3", 12, OK, MONO, "middle", 700)
d.arrow([(272, 204), (208, 204)], OK, "ok", 1.5, dash="4 3")
d.t(236, 222, "A3", 12, OK, MONO, "middle", 700)

# Track A Boxes
d.tone(28, 148, 176, 76, INFO, r=6, op="12", sw=1.1)
d.t(116, 176, "시작: 호스트 A", 13, INK, KR, "middle", 600)
d.t(116, 202, "10.0.1.10:5000", 11, MUTED, MONO, "middle")

d.tone(272, 148, 176, 76, OK, r=6, op="12", sw=1.2)
d.t(360, 176, "EIM NAT", 13, OK, MONO, "middle", 600)
d.t(360, 202, "203.0.113.10:4001", 11, INK, MONO, "middle")

d.tone(520, 144, 184, 64, INFO, r=6, op="12", sw=1.1)
d.t(612, 170, "STUN :3478", 12, INFO, MONO, "middle", 600)
d.t(612, 194, "매핑 응답", 13, MUTED, KR, "middle")

d.tone(776, 148, 176, 76, OK, r=6, op="12", sw=1.1)
d.t(864, 176, "피어 B", 13, INK, KR, "middle", 600)
d.t(864, 202, "192.0.2.20:6000", 11, MUTED, MONO, "middle")

# ── Track B: APDM 차단 후 역방향 릴레이 ────────────────────────────────────
# B1: Direct attempt blocked at APDM NAT (upper orthogonal path)
d.arrow([(864, 412), (864, 356), (360, 356), (360, 408)], BAD, "bad", 1.5, dash="4 3")
d.t(612, 344, "B1 :4101 차단", 13, BAD, KR, "middle", 600)

# B2: Outbound reverse connection A -> APDM NAT -> Relay :443
d.arrow([(204, 436), (268, 436)], INFO, "info", 1.5)
d.t(236, 424, "B2", 12, INFO, MONO, "middle", 700)

d.arrow([(448, 436), (516, 436)], INFO, "info", 1.5)
d.t(484, 424, "B2", 12, INFO, MONO, "middle", 700)

# B3: Client B -> Relay :443
d.arrow([(776, 456), (708, 456)], INFO, "info", 1.5)
d.t(740, 444, "B3", 12, INFO, MONO, "middle", 700)

# B4: Reverse delivery Relay -> APDM NAT -> Agent A (FOCAL ACC)
d.arrow([(520, 476), (452, 476)], ACC, "acc", 1.6, dash="4 3")
d.t(484, 496, "B4", 12, ACC, MONO, "middle", 700)

d.arrow([(272, 476), (208, 476)], ACC, "acc", 1.6, dash="4 3")
d.t(236, 496, "B4", 12, ACC, MONO, "middle", 700)

# Track B Boxes
d.tone(28, 412, 176, 84, INFO, r=6, op="12", sw=1.1)
d.t(116, 442, "에이전트 A", 13, INK, KR, "middle", 600)
d.t(116, 468, "10.0.1.10:5001", 11, MUTED, MONO, "middle")

d.tone(272, 412, 176, 84, WARN, r=6, op="12", sw=1.2)
d.t(360, 442, "APDM NAT", 13, WARN, MONO, "middle", 600)
d.t(360, 468, ":4101 ≠ :4102", 11, INK, MONO, "middle")

# FOCAL 1곳: 공인 릴레이
d.tone(520, 412, 184, 84, ACC, r=6, op="1C", sw=1.6)
d.t(612, 442, "릴레이 :443", 13, ACC, KR, "middle", 600)
d.t(612, 468, "198.51.100.50", 11, INK, MONO, "middle")

d.tone(776, 412, 176, 84, INFO, r=6, op="12", sw=1.1)
d.t(864, 442, "클라이언트 B", 13, INK, KR, "middle", 600)
d.t(864, 468, "192.0.2.20", 11, MUTED, MONO, "middle")

# Compact values below boxes (inside respective zones)
d.t(360, 528, "포트 불일치", 13, WARN, KR, "middle")
d.t(612, 528, "역방향 브리지", 13, ACC, KR, "middle", 600)

# Legend
d.legend(
    LEG_Y,
    [
        ("아웃바운드 · 요청", INFO),
        ("EIM 직접 도달", OK),
        ("APDM 포트 변경", WARN),
        ("직접 시도 차단", BAD),
        ("역방향 릴레이 (초점)", ACC),
    ],
)

d.save("07-02.nat-traversal-options.svg")
