#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 4254 §7.1·§7.2 (direct-tcpip, tcpip-forward, forwarded-tcpip), OpenBSD ssh(1) -L/-R, sshd_config(5) GatewayPorts
# 타입 스펙: type-architecture
"""로컬 포워딩(-L, A1~A3)과 원격 포워딩(-R, B1~B4)의 소켓 listen/connect 주체, RFC 4254 채널명, GatewayPorts 바인딩 경계 대비."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


def zone_w(txt, sz):
    return sum(
        sz * 0.86 if "가" <= ch <= "힣" else (sz * 0.28 if ch in " .·:/-()" else sz * 0.52)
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
        tw = int(zone_w(label, size)) + 12
        self.o.append(
            f'<rect x="{x + 12}" y="{y - int(size * 0.75)}" width="{tw}" '
            f'height="{int(size * 1.5)}" fill="{PAPER}"/>'
        )
        self.t(x + 18, y + int(size * 0.35), label, size, c, KR if kr else MONO, "start", 600)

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


W, H = 984, 628
LEG_Y = 584
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "LOCAL (-L) VS REMOTE (-R) PORT FORWARDING ARCHITECTURE",
    "로컬 포워딩(-L)과 원격 포워딩(-R) 소켓·채널 대조",
    "상단 로컬 포워딩(-L 127.0.0.1:5432:10.10.2.20:5432, A1~A3)은 로컬 ssh가 127.0.0.1:5432에서 listen하고 "
    "direct-tcpip 채널로 원격 sshd(10.10.1.10:22)가 내부 DB 10.10.2.20:5432에 connect한다. "
    "하단 원격 포워딩(-R 8080:127.0.0.1:3000, B1~B4)은 로컬 ssh가 tcpip-forward 전역 요청(B1)으로 "
    "원격 sshd에 8080 리스너를 연 뒤, 기본 GatewayPorts no에서 서버 로컬 요청(B2)을 forwarded-tcpip 역채널(B3)로 받아 로컬 앱 127.0.0.1:3000에 connect한다(B4). "
    "원격 바인딩 범위는 sshd_config GatewayPorts(기본 no는 127.0.0.1 강제, clientspecified는 클라이언트 지정 허용)가 통제한다.",
    lead="-L 은 로컬 listen → 원격 connect(direct-tcpip) · -R 은 원격 listen → 로컬 connect(forwarded-tcpip)로 방향이 반대입니다",
)

# ── Track A: 로컬 포워딩 (-L) ──────────────────────────────────────────────
d.t(16, 104, "A. 로컬 포워딩 (-L 127.0.0.1:5432:10.10.2.20:5432)", 13, OK, KR, "start", 600)

d.zone(16, 120, 416, 144, "로컬 호스트 · 198.51.100.10", size=13, c=MUTED)
d.zone(552, 120, 416, 144, "원격 내부망 · 10.10.0.0/16", size=13, c=MUTED)

# Track A Arrows (y = 196, Left -> Right)
d.arrow([(184, 196), (252, 196)], INFO, "info", 1.5)
d.t(218, 182, "A1", 12, INFO, MONO, "middle", 700)
d.t(218, 214, ":5432", 11, MUTED, MONO, "middle")

d.arrow([(420, 196), (564, 196)], OK, "ok", 1.6)
d.t(492, 182, "A2 direct-tcpip", 11, OK, MONO, "middle", 700)
d.t(492, 216, "암호화 TCP :22", 13, MUTED, KR, "middle")

d.arrow([(732, 196), (800, 196)], OK, "ok", 1.5)
d.t(766, 182, "A3", 12, OK, MONO, "middle", 700)
d.t(766, 214, "connect()", 11, MUTED, MONO, "middle")

# Track A Nodes (y=152, h=88)
d.tone(28, 152, 156, 88, INFO, r=6, op="12", sw=1.1)
d.t(106, 176, "시작: 로컬 DB 앱", 13, INK, KR, "middle", 600)
d.t(106, 198, "connect()", 11, INFO, MONO, "middle")
d.t(106, 220, "127.0.0.1:5432", 11, MUTED, MONO, "middle")

d.tone(252, 152, 168, 88, OK, r=6, op="12", sw=1.1)
d.t(336, 176, "로컬 ssh", 13, INK, KR, "middle", 600)
d.t(336, 198, "listen() :5432", 11, OK, MONO, "middle", 600)
d.t(336, 220, "기본 127.0.0.1", 13, MUTED, KR, "middle")

d.tone(564, 152, 168, 88, OK, r=6, op="12", sw=1.1)
d.t(648, 176, "SSH 서버 sshd", 13, INK, KR, "middle", 600)
d.t(648, 198, "10.10.1.10:22", 11, OK, MONO, "middle")
d.t(648, 220, "원격 host 해석", 13, MUTED, KR, "middle")

d.tone(800, 152, 156, 88, INFO, r=6, op="12", sw=1.1)
d.t(878, 176, "내부 DB", 13, INK, KR, "middle", 600)
d.t(878, 198, "10.10.2.20:5432", 11, INFO, MONO, "middle")
d.t(878, 220, "src=10.10.1.10", 11, MUTED, MONO, "middle")

# ── Track Divider ──────────────────────────────────────────────────────────
d.line(16, 288, W - 16, 288, RULE, 1.0, "6 4")

# ── Track B: 원격 포워딩 (-R) ──────────────────────────────────────────────
d.t(16, 316, "B. 원격 포워딩 (-R 8080:127.0.0.1:3000)", 13, WARN, KR, "start", 600)

d.zone(16, 332, 416, 224, "로컬 호스트 · 198.51.100.10", size=13, c=MUTED)
d.zone(552, 332, 416, 224, "원격 내부망 · 10.10.0.0/16", size=13, c=MUTED)

# Track B Control Arrow B1: tcpip-forward global request (Left -> Right, orthogonal ㄷ-path)
d.arrow([(336, 424), (336, 380), (648, 380), (648, 424)], WARN, "warn", 1.4, dash="4 3")
d.t(492, 366, "B1 tcpip-forward", 11, WARN, MONO, "middle", 700)
d.t(492, 398, "리슨 요청", 13, MUTED, KR, "middle")

# Track B Data Arrows (y = 476, Right -> Left)
d.arrow([(800, 476), (736, 476)], INFO, "info", 1.5)
d.t(768, 462, "B2", 12, INFO, MONO, "middle", 700)
d.t(768, 496, ":8080", 11, MUTED, MONO, "middle")

d.arrow([(560, 476), (420, 476)], WARN, "warn", 1.6)
d.t(490, 462, "B3 forwarded-tcpip", 11, WARN, MONO, "middle", 700)
d.t(490, 496, "역방향 암호화 :22", 13, MUTED, KR, "middle")

d.arrow([(252, 476), (184, 476)], WARN, "warn", 1.5)
d.t(218, 462, "B4", 12, WARN, MONO, "middle", 700)
d.t(218, 496, "connect()", 11, MUTED, MONO, "middle")

# Track B Nodes (y=424, h=104)
d.tone(28, 424, 156, 104, INFO, r=6, op="12", sw=1.1)
d.t(106, 452, "로컬 웹 앱", 13, INK, KR, "middle", 600)
d.t(106, 476, "listen() :3000", 11, INFO, MONO, "middle")
d.t(106, 500, "127.0.0.1:3000", 11, MUTED, MONO, "middle")

d.tone(252, 424, 168, 104, WARN, r=6, op="12", sw=1.1)
d.t(336, 452, "로컬 ssh", 13, INK, KR, "middle", 600)
d.t(336, 476, "connect() :3000", 11, WARN, MONO, "middle", 600)
d.t(336, 500, "역채널 수신", 13, MUTED, KR, "middle")

# FOCAL 1곳: sshd GatewayPorts binding boundary
d.tone(560, 424, 176, 104, ACC, r=6, op="1C", sw=1.5)
d.t(648, 446, "SSH 서버 sshd", 13, ACC, KR, "middle", 600)
d.t(648, 468, "listen() :8080", 11, INK, MONO, "middle", 600)
d.t(648, 492, "no → 127.0.0.1", 11, ACC, MONO, "middle", 600)
d.t(648, 514, "clientspecified → *", 11, MUTED, MONO, "middle")

d.tone(800, 424, 156, 104, INFO, r=6, op="12", sw=1.1)
d.t(878, 452, "시작: 원격 요청", 13, INK, KR, "middle", 600)
d.t(878, 476, "connect() :8080", 11, INFO, MONO, "middle")
d.t(878, 500, "서버 로컬 (기본)", 13, MUTED, KR, "middle")

# Legend
d.legend(
    LEG_Y,
    [
        ("호출 · 대상 앱", INFO),
        ("로컬 포워딩 (-L)", OK),
        ("원격 포워딩 (-R)", WARN),
        ("GatewayPorts 경계 (초점)", ACC),
    ],
)

d.save("07-01.local-vs-remote-forwarding.svg")
