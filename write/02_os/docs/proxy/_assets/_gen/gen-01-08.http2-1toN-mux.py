#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""L4 연결 고착과 L7 프록시의 HTTP/2 1:N 스트림 종단·분배 비교 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 992, 1028
LEG_Y = 984
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-08 · HTTP/2 1:N MUX",
    "L4 연결 고착과 L7 프록시의 HTTP/2 1:N 스트림 분배",
    "클라이언트(10.0.1.10:52410)가 포트 443 으로 단일 TCP+TLS+HTTP/2 연결을 열고 Stream 1·3·5 를 보낼 때, "
    "위 L4(kube-proxy) 패널은 첫 NEW(SYN) 패킷에서 nat 규칙이 정하고 conntrack 5-tuple 로 기록한 "
    "Pod A(10.244.1.11:443)에 핸드셰이크 뒤 ESTABLISHED 패킷인 Stream 1·3·5 가 모두 고착되고 Pod B·C 가 유휴로 남는 흐름을, "
    "아래 EndpointSlice·뒷단 HTTP/2 설정 L7 프록시 패널은 앞단 연결을 종단·매핑해 ClusterIP 를 우회하고 "
    "실IP 3개 풀(uS1)로 분배한 뒤 각 백엔드의 200 응답이 도착하는 즉시 원래 Stream ID 로 복원해 개별 반환하는 흐름을 비교한다.",
    lead="시작: 클라이언트가 포트 443 으로 TCP+H2 연결 1개를 열고 Stream 1·3·5 를 보낼 때 L4 와 L7 분배 경로 비교",
)

# Shared 5-column lifeline x-coordinates (all multiples of 4)
COLS = {
    "client": (96, 144),
    "proxy": (332, 216),
    "podA": (548, 136),
    "podB": (724, 136),
    "podC": (900, 136),
}
CX = {k: v[0] for k, v in COLS.items()}


def draw_panel_frame(y, h, title, color):
    d.o.append(
        f'<rect x="12" y="{y}" width="968" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{RULE}" stroke-width="1"/>'
    )
    d.t(24, y + 22, title, 13, color, KR, "start", 600)


def draw_actors(y0, specs):
    h_box = 48
    for key, title, sub in specs:
        cx, w = COLS[key]
        d.box(cx - w // 2, y0, w, h_box, PAPER2, RULE, 1.0)
        d.t(cx, y0 + 20, title, 13, INK, KR if is_kr(title) else MONO, "middle", 600)
        sub_kr = is_kr(sub)
        d.t(cx, y0 + 39, sub, 13 if sub_kr else 11, MUTED, KR if sub_kr else MONO, "middle")


def rail(key, y1, y2):
    d.line(CX[key], y1, CX[key], y2, RULE, 1.0, "3 5")


def act(key, y1, y2):
    cx = CX[key]
    d.o.append(
        f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


def msg(a, b, y, label, c, mk, dash=None, sub=None, label_x=None, a_bar=True, b_bar=True):
    x1, x2 = CX[a], CX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + (6 if a_bar else 2) * dr
    ax2 = x2 - (6 if b_bar else 2) * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = label_x if label_x is not None else (x1 + x2) // 2
    sz = 13 if is_kr(label) else 12
    d.t(mx, y - 10, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        dy = 18 if ssz >= 13 else 16
        d.t(mx, y + dy, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def badge(key, y, w, txt, c=None, tinted=True):
    cx = CX[key]
    h = 28
    if tinted and c is not None:
        d.tone(cx - w // 2, y, w, h, c, r=6, op="16", sw=1.2)
        tc = c
        wt = 600
    else:
        d.box(cx - w // 2, y, w, h, PAPER2, RULE, 1.0)
        tc = MUTED
        wt = 400
    sz = 13 if is_kr(txt) else 11
    d.t(cx, y + 18, txt, sz, tc, KR if is_kr(txt) else MONO, "middle", wt)


# ==============================================================================
# PANEL A: L4 (kube-proxy) — 1 TCP -> 1 Pod pinning
# ==============================================================================
draw_panel_frame(96, 328, "A · L4 — 1 TCP → Pod A 고착", BAD)
draw_actors(
    132,
    [
        ("client", "Client", "10.0.1.10"),
        ("proxy", "L4 (kube-proxy)", "ClusterIP 10.96.0.10:443"),
        ("podA", "Pod A", "10.244.1.11"),
        ("podB", "Pod B", "10.244.2.12"),
        ("podC", "Pod C", "10.244.3.13"),
    ],
)

# Panel A lifelines (broken cleanly around conntrack chip and ending at outcome badges)
rail("client", 184, 408)
rail("proxy", 184, 240)
rail("proxy", 268, 408)
rail("podA", 184, 380)
rail("podB", 184, 380)
rail("podC", 184, 380)

# Panel A activation bars
act("proxy", 200, 236)
act("proxy", 272, 372)
act("podA", 288, 372)

# Panel A messages & conntrack pin
msg("client", "proxy", 208, "A1 NEW · SYN", INFO, "info", sub=":52410 → :443", a_bar=False)
badge("proxy", 240, 216, "nat DNAT · conntrack 5-tuple", BAD, tinted=True)
msg("proxy", "podA", 296, "A2 DNAT · SYN", INFO, "info", sub="10.244.1.11:443")
msg("client", "proxy", 332, "A3 ESTAB · S1·S3·S5", BAD, "bad", sub="같은 TCP · 미해독", a_bar=False)
msg("proxy", "podA", 364, "A4 nat 생략 · S1·S3·S5", BAD, "bad")

# Panel A outcome badges
badge("podA", 380, 120, "3/3 집중", BAD, tinted=True)
badge("podB", 380, 104, "유휴 0", tinted=False)
badge("podC", 380, 104, "유휴 0", tinted=False)

# ==============================================================================
# PANEL B: L7 Proxy — 1 TCP -> Stream ID Mapping -> N Pod Pool
# ==============================================================================
draw_panel_frame(440, 528, "B · L7 — 1 TCP → 3 Pod 분배", OK)
draw_actors(
    476,
    [
        ("client", "Client", "10.0.1.10"),
        ("proxy", "L7 프록시", "EndpointSlice · 뒷단 H2"),
        ("podA", "Pod A", ".11"),
        ("podB", "Pod B", ".12"),
        ("podC", "Pod C", ".13"),
    ],
)

# Panel B lifelines (broken cleanly around focal box and restore chip)
rail("client", 528, 952)
rail("proxy", 528, 584)
rail("proxy", 636, 748)
rail("proxy", 776, 952)
rail("podA", 528, 924)
rail("podB", 528, 924)
rail("podC", 528, 924)

# Panel B activation bars (overlapping Pod bars show parallel execution & async replies)
act("proxy", 544, 576)
act("proxy", 644, 740)
act("proxy", 784, 924)
act("podA", 656, 908)
act("podB", 688, 812)
act("podC", 720, 860)

# Panel B front-end single TCP+H2 connection
msg("client", "proxy", 552, "B1 1 TCP+H2 (S1·S3·S5)", INFO, "info", sub=":52410 → :443", a_bar=False)

# FOCAL 1: L7 TLS/H2 termination + Stream ID mapping + ClusterIP bypass
d.tone(214, 584, 236, 52, ACC, r=6, op="14", sw=1.6)
d.t(332, 604, "TLS·H2 종단 · Stream 매핑", 13, ACC, KR, "middle", 600)
d.t(332, 624, "ClusterIP 우회 · H2 풀 3개", 13, INK, KR, "middle")

# Panel B back-end fan-out across 3 independent upstream TCP+H2 connections
msg("proxy", "podA", 664, "B2 S1 → uS1", OK, "ok", label_x=440)
msg("proxy", "podB", 696, "B3 S3 → uS1", OK, "ok", label_x=636)
msg("proxy", "podC", 728, "B4 S5 → uS1", OK, "ok", label_x=812)

# Panel B immediate per-stream restoration chip
badge("proxy", 748, 224, "Stream ID 복원 · 즉시 전달", OK, tinted=True)

# Panel B async out-of-order returns delivered immediately to Client on arrival
msg("podB", "proxy", 804, "B5 200 (uS1)", OK, "ok", dash="5 4", label_x=636)
msg("proxy", "client", 820, "B6 200 (S3)", OK, "ok", dash="5 4", b_bar=False)
msg("podC", "proxy", 852, "B7 200 (uS1)", OK, "ok", dash="5 4", label_x=812)
msg("proxy", "client", 868, "B8 200 (S5)", OK, "ok", dash="5 4", b_bar=False)
msg("podA", "proxy", 900, "B9 200 (uS1)", OK, "ok", dash="5 4", label_x=440)
msg(
    "proxy",
    "client",
    916,
    "B10 200 (S1)",
    OK,
    "ok",
    dash="5 4",
    sub="같은 앞단 TCP",
    b_bar=False,
)

# Panel B outcome badges
badge("podA", 924, 96, "1/3", OK, tinted=True)
badge("podB", 924, 96, "1/3", OK, tinted=True)
badge("podC", 924, 96, "1/3", OK, tinted=True)

# Legend
d.legend(
    LEG_Y,
    [
        ("앞단 1 TCP+H2 요청", INFO),
        ("L4 연결 고착", BAD),
        ("H2 종단·매핑 (focal)", ACC),
        ("L7 3-Pod 분산·응답", OK),
    ],
)

out_path = ASSETS / "01-08.http2-1toN-mux.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
