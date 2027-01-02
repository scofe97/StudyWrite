#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""03-01 WebSocket 프록시 핸드셰이크 — 기본 hop-by-hop 제거 실패(A1–A4)와 명시 전달 101 터널 전환(B1–B4).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 812
LANE_W = 224
Y0 = 96
H_BOX = 48
LX = {"client": 156, "proxy": 480, "upstream": 804}
FX, FY, FW, FH = 28, 160, 904, 580
DIV_Y = 432
RAIL_BOT = 752
LEG_Y = 768

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 03-01 · SEQUENCE",
    "WebSocket 프록시 — hop-by-hop 제거 실패와 101 터널 전환",
    "클라이언트, 기본 리버스 프록시(Nginx 1.29.7 미만 등), 업스트림 서버 사이에서 기본 설정이 Upgrade·Connection "
    "hop-by-hop 헤더를 제거하거나 HTTP/1.0 으로 내려 400/426 으로 실패하는 경로(A1–A4)와, "
    "HTTP/1.1 및 두 헤더를 명시 전달해 101 Switching Protocols 로 양방향 TCP 터널에 진입하는 경로(B1–B4)를 대조한다.",
    lead="기본 프록시는 hop-by-hop 헤더 제거·HTTP/1.0 변환으로 400/426 이 나고, 명시 전달 시 101 로 양방향 터널이 열립니다.",
)

# 1. Combined fragment (ALT) — z-order behind lifelines, activations, arrows
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{RULE}" stroke-width="1"/>'
)
# Operator tab top-left
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Divider between failure (A) and success (B) regions
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 2. Lifelines (dashed vertical)
for x in LX.values():
    d.line(x, Y0 + H_BOX + 4, x, RAIL_BOT, RULE, 1.0, "3 5")


# Guard labels positioned cleanly between client (156) and proxy (480) lifelines
def guard(x, y, txt, c):
    d.t(x, y, txt, 11, c, MONO, "start", 600)


guard(180, FY + 18, "[default: strip hop-by-hop]", WARN)
guard(180, DIV_Y + 20, "[explicit: HTTP/1.1 + Upgrade/Connection]", OK)

# 3. Actor boxes
actors = [
    ("client", "클라이언트", "Browser / ws://"),
    ("proxy", "리버스 프록시", "Nginx <1.29.7 등 기본"),
    ("upstream", "업스트림 서버", "WebSocket App"),
]
for key, title, sub in actors:
    x = LX[key]
    d.box(x - LANE_W // 2, Y0, LANE_W, H_BOX, PAPER2, RULE, 1.0)
    d.t(x, Y0 + 20, title, 13, INK, KR, "middle", 600)
    sub_sz = 13 if is_kr(sub) else 11
    d.t(x, Y0 + 39, sub, sub_sz, MUTED, KR if is_kr(sub) else MONO, "middle")


# 4. Activation bars — split cleanly around lane chip at proxy y=268 (255..281)
def act(key, y1, y2):
    x = LX[key]
    d.o.append(
        f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


# Region A activations
act("proxy", 216, 244)
act("proxy", 292, 412)
act("upstream", 308, 376)

# Region B activations
act("proxy", 488, 660)
act("upstream", 540, 612)


# 5. Message arrows & lane chips
def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + (6 if a != "client" else 2) * dr
    ax2 = x2 - (8 if b != "client" else 2) * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    sz = 13 if is_kr(label) else 11
    d.t(mx, y - 10, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        sub_y = y + (20 if is_kr(sub) else 18)
        d.t(mx, sub_y, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def lane_chip(key, y, txt, c, w=208):
    x = LX[key]
    h = 26
    d.o.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    d.tone(x - w // 2, y - h // 2, w, h, c, r=4, op="18", sw=1.1)
    sz = 13 if is_kr(txt) else 11
    d.t(x, y + 5, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


# --- Region A: default proxy strips hop-by-hop / downgrades to HTTP/1.0 ---
msg("client", "proxy", "A1 GET /ws/chat HTTP/1.1", 220, INFO, "info", sub="Upgrade: websocket · Connection: Upgrade")
lane_chip("proxy", 268, "hop-by-hop 제거 또는 1.0 변환", WARN, w=252)
msg("proxy", "upstream", "A2 GET /ws/chat HTTP/1.0", 316, WARN, "warn", sub="Connection: close")
msg("upstream", "proxy", "A3 400 / 426", 372, BAD, "bad", dash="4 3")
msg("proxy", "client", "A4 400 / 426", 408, BAD, "bad", dash="4 3")

# --- Region B: explicit HTTP/1.1 + Upgrade/Connection pass-through ---
msg("client", "proxy", "B1 GET /ws/chat HTTP/1.1", 496, INFO, "info", sub="Upgrade: websocket · Connection: Upgrade")
msg("proxy", "upstream", "B2 GET /ws/chat HTTP/1.1", 548, INFO, "info", sub="Upgrade: websocket · Connection: Upgrade")
# 101 Switching Protocols return (dashed upstream->proxy, solid proxy->client; unified ACC focal)
msg("upstream", "proxy", "B3 101 Switching Protocols", 604, ACC, "acc", dash="4 3")
msg("proxy", "client", "B4 101 Switching Protocols", 648, ACC, "acc")

# Bidirectional TCP tunnel band below B4 (parallel opposing arrows across both hops)
d.t((LX["client"] + LX["proxy"]) / 2, 688, "양방향 TCP 터널", 13, OK, KR, "middle", 600)
d.t((LX["proxy"] + LX["upstream"]) / 2, 688, "원시 바이트 전달", 13, OK, KR, "middle", 600)
d.path(f"M {LX['client'] + 4} 700 L {LX['proxy'] - 8} 700", OK, 1.5, m="ok")
d.path(f"M {LX['proxy'] + 8} 700 L {LX['upstream'] - 8} 700", OK, 1.5, m="ok")
d.path(f"M {LX['upstream'] - 4} 716 L {LX['proxy'] + 8} 716", OK, 1.5, m="ok")
d.path(f"M {LX['proxy'] - 8} 716 L {LX['client'] + 8} 716", OK, 1.5, m="ok")

# 6. Legend (all 5 colors used in body; no internal jargon)
d.legend(
    LEG_Y,
    [
        ("요청", INFO),
        ("제거·1.0", WARN),
        ("400·426", BAD),
        ("101 전환", ACC),
        ("터널 유지", OK),
    ],
)

out_path = ASSETS / "03-01.upgrade-hop-by-hop-tunnel.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
