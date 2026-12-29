#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""04-02 Dante(sockd) 인터페이스·권한 분리·원격 DNS 경계 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 984, 464
LEG_Y = 420
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 04-02 · ARCHITECTURE",
    "Dante 인터페이스·권한 분리와 원격 DNS 경로",
    "내부 클라이언트(192.168.0.10)가 socks5h://(ATYP=0x03)로 Dante의 internal(0.0.0.0:1080)에 "
    "접속하면, user.unprivileged 비특권 워커가 권한 분리 상태로 규칙을 평가하고 서버 측 리졸버로 "
    "원격 DNS(기본 UDP :53, resolveprotocol: tcp 설정 시 TCP :53)를 조회한 뒤 external(enp0s3)을 "
    "통해 외부 목적지(ifconfig.me:443)로 TCP·UDP 트래픽을 중계하는 아키텍처입니다.",
    lead="internal(수신)·비특권 워커(인증·규칙)·원격 DNS 조회·external(송출) 네 경계가 분리됩니다.",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 12
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 20, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


def node(x, y, w, h, title, sub, stroke=RULE, fill=PAPER2, sw=1.1, title_c=INK):
    d.box(x, y, w, h, fill, stroke, sw)
    t_kr = is_kr(title)
    s_kr = is_kr(sub)
    d.t(x + w / 2, y + 24, title, 13 if t_kr else 12, title_c, KR if t_kr else MONO, "middle", 600)
    d.t(x + w / 2, y + 46, sub, 13 if s_kr else 12, MUTED, KR if s_kr else MONO, "middle")


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    sz = 13 if is_kr(txt) else 11
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, anchor, 600)


# 1. Zones (z-order: bg -> zones -> arrows -> nodes)
# Zone 1: x=16..184 (w=168), Gap 1: 184..284 (100px)
# Zone 2: x=284..692 (w=408), Gap 2: 692..800 (108px)
# Zone 3: x=800..968 (w=168)
zone(16, 100, 168, 292, "INTERNAL LAN", MUTED)
zone(284, 100, 408, 292, "DANTE HOST (sockd)", MUTED)
zone(800, 100, 168, 292, "EXTERNAL / DNS", MUTED)

# 2. Orthogonal connectors (all axis-aligned, behind boxes)
# Arrow 1: Client -> internal (x: 172 -> 296, len=124)
d.arrow([(172, 180), (296, 180)], INFO, "info", 1.5)
# Secondary non-HTTP client -> internal via orthogonal L-path (no crossing)
d.arrow([(172, 324), (234, 324), (234, 200), (296, 200)], INFO, "info", 1.3, dash="4 3")

# Arrow 2: internal -> unprivileged worker (y: 212 -> 292, len=80)
d.arrow([(370, 212), (370, 292)], ACC, "acc", 1.6)

# Arrow 3: unprivileged worker -> server DNS resolver (x: 444 -> 532, len=88)
d.arrow([(444, 324), (532, 324)], WARN, "warn", 1.5)

# Arrow 4: server DNS resolver <-> DNS server (x: 680 -> 812, len=132)
d.arrow([(680, 312), (812, 312)], WARN, "warn", 1.5)
d.arrow([(812, 340), (680, 340)], WARN, "warn", 1.4, dash="4 3")

# Arrow 5: server DNS resolver -> external NIC (y: 292 -> 212, len=80)
d.arrow([(606, 292), (606, 212)], OK, "ok", 1.5)

# Arrow 6: external NIC -> external target (x: 680 -> 812, len=132)
d.arrow([(680, 180), (812, 180)], OK, "ok", 1.6)

# 3. Nodes
# Zone 1: Internal LAN clients (x=28..172, w=144)
node(28, 148, 144, 64, "시작: 클라이언트", "192.168.0.10", stroke=INFO, sw=1.2)
node(28, 292, 144, 64, "비HTTP 앱", "TCP · UDP", stroke=INFO, sw=1.0)

# Zone 2: Dante host (left x=296..444 w=148, mid gap 444..532 88px, right x=532..680 w=148)
node(296, 148, 148, 64, "internal 수신", "0.0.0.0:1080", stroke=INFO, sw=1.2)

# Focal 1: unprivileged worker (privilege separation + rule eval)
d.tone(296, 292, 148, 64, ACC, r=6, op="14", sw=1.6)
d.t(370, 316, "비특권 워커", 13, ACC, KR, "middle", 600)
d.t(370, 338, "unprivileged", 12, MUTED, MONO, "middle")

node(532, 292, 148, 64, "서버 DNS 조회", "resolveprotocol", stroke=WARN, sw=1.2)
node(532, 148, 148, 64, "external 송출", "enp0s3", stroke=OK, sw=1.2)

# Zone 3: External target & DNS server (x=812..956, w=144)
node(812, 148, 144, 64, "외부 목적지", "ifconfig.me:443", stroke=OK, sw=1.2)
node(812, 292, 144, 64, "DNS 서버", "TCP·UDP :53", stroke=WARN, sw=1.2)

# 4. Connector labels (strictly inside open gaps, clear of borders and boxes)
alabel(234, 166, "1 socks5h://", INFO)
alabel(380, 256, "2 권한 분리", ACC, anchor="start")
alabel(488, 308, "3 ATYP=0x03", WARN)
alabel(746, 298, "4 TCP·UDP", WARN)
alabel(746, 360, "IP 응답", WARN)
alabel(596, 256, "5 출구 바인딩", OK, anchor="end")
alabel(746, 166, "6 외부 전달", OK)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("내부 요청", INFO),
        ("권한 분리 (focal)", ACC),
        ("원격 DNS", WARN),
        ("외부 송출", OK),
    ],
)

out_path = ASSETS / "04-02.dante-interface-and-dns.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
