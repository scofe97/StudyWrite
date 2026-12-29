#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""04-01 HTTPS 일반 CONNECT 터널과 SSL Bump(MITM) 시퀀스 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 912
LEG_Y = 868
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 04-01 · SEQUENCE",
    "일반 CONNECT 터널과 SSL Bump 시퀀스 비교",
    "클라이언트(curl -x)와 Squid 프록시(:3128), 오리진 서버(google.com:443) 사이에서 "
    "상단 A 구간은 평문 CONNECT 뒤 단일 종단 TLS를 원시 중계(터널 종료 시 TCP_TUNNEL/200 기록, 경로 불투명)하고, "
    "하단 B 구간은 CONNECT·200·ClientHello(SNI) 뒤 SSL Bump로 사설 CA 동적 서명을 거쳐 TLS를 둘로 분리하고 Squid 내부에서 /api/users 경로를 복호화하는 비교입니다.",
    lead="시작: 클라이언트가 Squid(:3128)를 거쳐 google.com:443 으로 HTTPS 요청을 보낼 때 두 국면 비교",
)

COLS = {
    "client": (160, 200),
    "squid": (480, 216),
    "origin": (800, 200),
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


# 1. Actor headers
draw_actors(
    96,
    [
        ("client", "클라이언트", "curl -x"),
        ("squid", "Squid 프록시", ":3128"),
        ("origin", "오리진 서버", "google.com:443"),
    ],
)

# 2. Combined Fragment ALT frame (drawn before lifelines/messages)
FX, FY, FW, FH = 112, 164, 736, 680
DIV_Y = 416
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{RULE}" stroke-width="1"/>'
)
# Operator tab (uppercase mono eyebrow)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="20" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 13, "ALT", 9, MUTED, MONO, "middle", 600)
# Guard 1
d.t(FX + 64, FY + 16, "[A: CONNECT]", 12, OK, MONO, "start", 600)
# Region divider + Guard 2
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")
d.t(FX + 64, DIV_Y + 20, "[B: SSL Bump]", 12, WARN, MONO, "start", 600)

# 3. Lifelines (broken around focal box y=660..716 on squid)
rail("client", 152, 840)
rail("squid", 152, 660)
rail("squid", 716, 840)
rail("origin", 152, 840)

# 4. Activation bars
act("squid", 208, 368)
act("origin", 252, 368)
act("squid", 468, 656)
act("squid", 720, 820)
act("origin", 616, 820)

# 5. Region A: Plain CONNECT tunnel
msg("client", "squid", 216, "A1 CONNECT :443", INFO, "info", sub="평문 호스트명", a_bar=False)
msg("squid", "origin", 260, "A2 TCP 연결", INFO, "info")
msg("squid", "client", 300, "A3 200 OK", OK, "ok", dash="5 4", sub="터널 전환", b_bar=False)
msg("client", "squid", 352, "A4a TLS 암호문", OK, "ok", a_bar=False)
msg("squid", "origin", 352, "A4b 원시 중계", OK, "ok", sub="경로 불투명")
d.t(640, 396, "터널 종료 시 TCP_TUNNEL/200", 13, MUTED, KR, "middle")

# 6. Region B: SSL Bump (MITM)
msg("client", "squid", 476, "B1a CONNECT :443", INFO, "info", sub="step1 · 평문 호스트", a_bar=False)
msg("squid", "client", 528, "B1b 200 OK", INFO, "info", dash="5 4", sub="터널 전환", b_bar=False)
msg("client", "squid", 580, "B1c ClientHello(SNI)", INFO, "info", sub="step2 · SNI 읽기", a_bar=False)
msg("squid", "origin", 624, "B2 TLS #2 수립", INFO, "info", sub="공개 CA 검증")

# FOCAL 1 (ACC): Dynamic certificate generation & TLS split on Squid
d.tone(380, 660, 200, 56, ACC, r=6, op="14", sw=1.6)
d.t(480, 684, "사설 CA 동적 서명", 13, ACC, KR, "middle", 600)
d.t(480, 704, "TLS 분리·복호화", 13, INK, KR, "middle")

msg("squid", "client", 748, "B3 위조 인증서", WARN, "warn", dash="5 4", sub="피닝 시 중단", b_bar=False)
msg("client", "squid", 800, "B4 /api/users", WARN, "warn", sub="TLS #1 · Squid 복호화", a_bar=False)
msg("squid", "origin", 800, "B5 재암호화 전달", WARN, "warn", sub="TCP_MISS/200")

# 7. Legend
d.legend(
    LEG_Y,
    [
        ("연결 · 핸드셰이크", INFO),
        ("일반 터널", OK),
        ("사설 CA 서명 (focal)", ACC),
        ("복호화 · 피닝 충돌", WARN),
    ],
)

out_path = ASSETS / "04-01.https-connect-vs-sslbump.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
