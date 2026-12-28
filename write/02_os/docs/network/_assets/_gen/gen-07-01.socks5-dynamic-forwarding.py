#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 1928 §3-§6 (SOCKS5 ATYP=0x03 DOMAINNAME), RFC 4254 §7.2 (direct-tcpip), OpenSSH channels.c (channel_decode_socks5 / channel_pre_dynamic / channel_input_open_confirmation / channel_input_open_failure), OpenBSD ssh(1) -D, curl --socks5-hostname
# 타입 스펙: type-sequence
"""동적 포트 포워딩(-D) SOCKS5 핸드셰이크에서 socks5:// 로컬 DNS 실패와 socks5h:// ATYP=0x03 원격 DNS 해석·direct-tcpip 개통 대비."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class SeqFlow(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·ALT 프레임·활성화 바를 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, centers, y0=96, lane_w=204):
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

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None, bold=True):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        kr = has_kr(label)
        self.t(mx, y - 10, label, 13 if kr else 11, c, KR if kr else MONO, "middle", 600 if bold else 400)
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


W, H = 960, 820
LEG_Y = 772
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = SeqFlow(
    W,
    H,
    "RFC 1928 SOCKS5 · SSH -D DYNAMIC FORWARDING SEQUENCE",
    "동적 포워딩(-D) SOCKS5 협상과 원격 DNS 해석 순서",
    "앱(curl)이 로컬 ssh -D(127.0.0.1:1080)와 SOCKS5 인증 협상(1~2)을 마친 뒤, "
    "socks5:// 경로(3a)는 로컬에서 내부 도메인 api.internal을 조회해 NXDOMAIN과 외부 DNS 유출이 발생한다. "
    "반면 socks5h:// 경로(3b~8)는 ATYP=0x03으로 도메인 문자열을 전달하면 로컬 ssh가 성공 응답을 버퍼에 적재한 채 "
    "direct-tcpip 채널을 연다(4). 원격 sshd(10.10.1.10:22)가 내부 DNS(10.10.1.53:53)로 10.10.2.20을 해석(5)해 "
    "connect(6)하고 OPEN_CONFIRMATION(7)을 돌려주면 채널이 OPEN 되면서 REP=0x00 응답이 전송되고 스트림 중계가 시작된다(8).",
    lead="socks5:// 는 로컬 DNS 가 내부 이름을 못 풀고 유출하지만, socks5h:// 는 ATYP=0x03 으로 도메인을 원격 sshd 에 넘겨 해석합니다",
)

CENTERS = (120, 360, 600, 840)
d.lanes(
    [
        ("앱 (curl)", "198.51.100.10"),
        ("로컬 ssh -D", "127.0.0.1:1080"),
        ("원격 sshd", "10.10.1.10:22"),
        ("내부 DNS · 대상", "10.10.1.53 · .2.20"),
    ],
    CENTERS,
    y0=96,
    lane_w=204,
)
d.rails(756)

# Start trigger & SOCKS5 greeting (1~2)
d.t(132, 172, "시작: api.internal:8080 요청", 13, INFO, KR, "start", 600)
d.msg(
    "앱 (curl)",
    "로컬 ssh -D",
    "1 VER=0x05 METHOD=0x00",
    204,
    INFO,
    "info",
    sub="인증 협상",
)
d.act("로컬 ssh -D", 204, 260)
d.msg(
    "로컬 ssh -D",
    "앱 (curl)",
    "2 METHOD=0x00 수락",
    260,
    INFO,
    "info",
    dash="4 3",
)

# ALT combined fragment: socks5:// vs socks5h://
FX, FY, FW, FH = 24, 288, 912, 456
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

DIV_Y = 396
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# Region A: socks5:// local DNS failure
d.t(136, 312, "[A: socks5:// — 로컬 DNS 선조회]", 13, BAD, KR, "start", 600)
# 2-line masked box centered on App lifeline (x=120 -> 36..204, clear of FX=24 and lane 2 x=360)
d.o.append(
    f'<rect x="36" y="328" width="168" height="48" rx="8" '
    f'fill="{PAPER}" stroke="{BAD}" stroke-width="1.2"/>'
)
d.t(120, 348, "3a 로컬 DNS 조회", 13, BAD, KR, "middle", 600)
d.t(120, 368, "NXDOMAIN · 유출", 13, MUTED, KR, "middle")

# Region B: socks5h:// remote DNS resolution + direct-tcpip
d.t(136, 420, "[B: socks5h:// — ATYP=0x03 원격 해석]", 13, OK, KR, "start", 600)

# Focal message 3b (ACC)
d.msg(
    "앱 (curl)",
    "로컬 ssh -D",
    "3b CONNECT ATYP=0x03",
    456,
    ACC,
    "acc",
    sub="api.internal:8080",
)
d.act("로컬 ssh -D", 456, 700)

d.msg(
    "로컬 ssh -D",
    "원격 sshd",
    "4 direct-tcpip",
    508,
    OK,
    "ok",
    sub="ATYP=0x03 도메인 (:22)",
)
d.act("원격 sshd", 508, 652)

d.msg(
    "원격 sshd",
    "내부 DNS · 대상",
    "5 DNS 해석 → 10.10.2.20",
    556,
    OK,
    "ok",
    sub="10.10.1.53:53",
)

d.msg(
    "원격 sshd",
    "내부 DNS · 대상",
    "6 TCP connect() :8080",
    604,
    OK,
    "ok",
    sub="src=10.10.1.10",
)

d.msg(
    "원격 sshd",
    "로컬 ssh -D",
    "7 OPEN_CONFIRMATION",
    652,
    OK,
    "ok",
    dash="4 3",
    sub="채널 OPEN 전환",
)

d.msg(
    "로컬 ssh -D",
    "앱 (curl)",
    "8 REP=0x00 · 스트림 중계",
    700,
    OK,
    "ok",
    dash="4 3",
    sub="실패 시 0바이트 EOF",
)

d.legend(
    LEG_Y,
    [
        ("SOCKS5 협상", INFO),
        ("로컬 DNS 실패", BAD),
        ("ATYP=0x03 (초점)", ACC),
        ("원격 해석 · 중계", OK),
    ],
)

d.save("07-01.socks5-dynamic-forwarding.svg")
