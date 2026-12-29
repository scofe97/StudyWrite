#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""01-05 ClientHello SNI 엿보기(Peek)와 원본 바이트 재주입(Replay) 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 640
LEG_Y = 588
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-05 · SEQUENCE",
    "ClientHello SNI 엿보기와 원본 바이트 재주입",
    "클라이언트(198.51.100.10)가 TCP 연결 뒤 보낸 ClientHello를 L4 프록시(203.0.113.5:443)가 소비하지 않고 "
    "임시 버퍼에 복사해 5B TLS 레코드 헤더와 SNI(api.example.com)를 파싱한 뒤, 백엔드(192.0.2.20:8443)에 "
    "원본 ClientHello 바이트부터 재주입해 ServerHello와 암호문 스트림을 중계하는 순서입니다.",
    lead="시작: 클라이언트(198.51.100.10)가 443 포트로 ClientHello를 송신할 때 엿보기와 재주입 순서",
)

COLS = {
    "client": (148, 200),
    "proxy": (480, 224),
    "backend": (812, 200),
}
CX = {k: v[0] for k, v in COLS.items()}


def draw_actors(y0, specs):
    h_box = 52
    for key, title, sub in specs:
        cx, w = COLS[key]
        d.box(cx - w // 2, y0, w, h_box, PAPER2, RULE, 1.0)
        d.t(cx, y0 + 22, title, 13, INK, KR if is_kr(title) else MONO, "middle", 600)
        d.t(cx, y0 + 42, sub, 13 if is_kr(sub) else 12, MUTED, KR if is_kr(sub) else MONO, "middle")


def rail(key, y1, y2):
    d.line(CX[key], y1, CX[key], y2, RULE, 1.0, "3 5")


def act(key, y1, y2):
    cx = CX[key]
    d.o.append(
        f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


def msg(a, b, y, label, c, mk, dash=None, sub=None, a_bar=True, b_bar=True):
    x1, x2 = CX[a], CX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + (6 if a_bar else 2) * dr
    ax2 = x2 - (6 if b_bar else 2) * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) // 2
    sz = 13 if is_kr(label) else 12
    d.t(mx, y - 10, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        d.t(mx, y + (18 if ssz >= 13 else 16), sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


# Actor headers
draw_actors(
    100,
    [
        ("client", "클라이언트", "198.51.100.10"),
        ("proxy", "L4 프록시", "203.0.113.5:443"),
        ("backend", "백엔드 서버", "192.0.2.20:8443"),
    ],
)

# Lifelines (broken cleanly around focal peek box on proxy)
rail("client", 156, 568)
rail("proxy", 156, 276)
rail("proxy", 360, 568)
rail("backend", 156, 568)

# Activation bars
act("proxy", 172, 272)
act("proxy", 364, 556)
act("backend", 384, 524)

# 1. TCP 3-way handshake
msg("client", "proxy", 188, "1 TCP 3-way 완료", INFO, "info", sub="ESTABLISHED", a_bar=False)

# 2. ClientHello arrives at proxy
msg("client", "proxy", 244, "2 ClientHello", INFO, "info", sub="0x16 03 01 · api.example.com", a_bar=False)

# 3. FOCAL: Non-destructive peek into prefix buffer + SNI parse + timeout guard
d.tone(332, 276, 296, 84, ACC, r=6, op="14", sw=1.6)
d.t(480, 300, "3 버퍼 복사 · SNI 매칭", 13, ACC, KR, "middle", 600)
d.t(480, 324, "5B 헤더 · api.example.com", 13, INK, KR, "middle")
d.t(480, 346, "preread_timeout 감시", 13, MUTED, KR, "middle")

# 4. Upstream TCP connect after SNI matches backend
msg("proxy", "backend", 396, "4 백엔드 TCP 연결", INFO, "info", sub="192.0.2.20:8443")

# 5. Replay exact original ClientHello bytes from buffer
msg("proxy", "backend", 452, "5 원본 ClientHello 재주입", OK, "ok", sub="0x16 03 01… 바이트 보존")

# 6. Backend responds with ServerHello -> encrypted bidirectional relay
msg("backend", "proxy", 504, "6a ServerHello · Cert", OK, "ok", dash="5 4")
msg("proxy", "client", 548, "6b 암호문 양방향 중계", OK, "ok", dash="5 4", sub="이후 복호화 없이 전달", b_bar=False)

# Legend
d.legend(
    LEG_Y,
    [
        ("TCP · ClientHello 수신", INFO),
        ("버퍼 엿보기 · SNI 매칭 (focal)", ACC),
        ("원본 재주입 · 암호문 중계", OK),
    ],
)

out_path = ASSETS / "01-05.clienthello-peek-replay.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
