#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""proxy_buffering on 대 off(X-Accel-Buffering: no) 응답 전달과 배압 비교 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 808
LANE_W = 220
Y0 = 96
H_BOX = 48
LX = {"client": 176, "nginx": 480, "upstream": 784}
FX, FY, FW, FH = 40, 160, 880, 572
DIV_Y = 396
RAIL_BOT = 744
LEG_Y = 760
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-12 · BUFFERING ON VS OFF",
    "응답 버퍼링 켜짐 대 꺼짐과 느린 클라이언트 배압",
    "느린 클라이언트, Nginx, 업스트림 3생명선에서 proxy_buffering on 은 업스트림이 예시 50ms 만에 버퍼에 "
    "응답을 쏟고 워커로 복귀하는 반면, proxy_buffering off 또는 X-Accel-Buffering: no 는 "
    "proxy_buffer_size 단위로 즉시 플러시하되 느린 TCP ACK 배압으로 업스트림 워커가 예시 15s 내내 점유되는 차이를 보여 준다.",
    lead="예시 시나리오: 버퍼링 켜짐은 느린 수신(15s)을 Nginx 가 흡수하고, 꺼짐은 즉시 플러시 대신 워커를 15s 점유합니다.",
)

# 1. Combined fragment (ALT) — z-order: behind lifelines, activations, arrows
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{RULE}" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Divider between buffering on and buffering off
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 2. Lifelines (dashed vertical)
for x in LX.values():
    d.line(x, Y0 + H_BOX + 4, x, RAIL_BOT, RULE, 1.0, "3 5")


def guard(x, y, txt, c):
    sz = 12 if is_kr(txt) else 11
    lw = round(text_w(txt, sz) + 12)
    d.o.append(f'<rect x="{x - 4}" y="{y - 12}" width="{lw}" height="17" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, "start", 600)


guard(FX + 56, FY + 14, "[proxy_buffering on]", OK)
guard(FX + 12, DIV_Y + 18, "[proxy_buffering off / X-Accel-Buffering: no]", ACC)

# 3. Actor boxes
actors = [
    ("client", "느린 클라이언트", "모바일 · 스트리밍 수신"),
    ("nginx", "리버스 프록시 Nginx", "워커 메모리 · 디스크"),
    ("upstream", "업스트림 (WAS)", "워커 스레드 풀"),
]
for key, title, sub in actors:
    x = LX[key]
    d.box(x - LANE_W // 2, Y0, LANE_W, H_BOX, PAPER2, RULE, 1.0)
    d.t(x, Y0 + 21, title, 13, INK, KR, "middle", 600)
    d.t(x, Y0 + 39, sub, 13, MUTED, KR, "middle")


# 4. Activation bars
def act(key, y1, y2, stroke=MUTED, fill_op="14"):
    x = LX[key]
    d.o.append(
        f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}{fill_op}" stroke="{stroke}" stroke-width="0.9"/>'
    )


# Region 1 activations (upstream finishes fast in 50ms)
act("nginx", 212, 368)
act("upstream", 248, 300, stroke=OK)

# Region 2 activations (upstream stays busy for full 15s)
act("nginx", 452, 672)
act("upstream", 488, 684, stroke=BAD)


# 5. Message arrows & labels (sit cleanly in 304px gap between lifelines)
def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + (6 if a != "client" else 2) * dr
    ax2 = x2 - (8 if b != "client" else 2) * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5 if c != ACC else 1.8, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    sz = 13 if is_kr(label) else 11
    d.t(mx, y - 9, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        d.t(mx, y + 17, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def stalled_msg(a, b, label, y, c=BAD, sub=None):
    """클라이언트 ACK 정체처럼 중간에서 막힌 흐름을 점선 + X 표시로 그린다."""
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + 4 * dr
    stop_x = int(x1 + (x2 - x1) * 0.62)
    d.path(f"M {ax1} {y} L {stop_x} {y}", c, 1.6, dash="4 3")
    d.line(stop_x - 5, y - 5, stop_x + 5, y + 5, c, 2.2)
    d.line(stop_x - 5, y + 5, stop_x + 5, y - 5, c, 2.2)
    mx = (x1 + x2) / 2
    d.t(mx, y - 13, label, 13, c, KR, "middle", 600)
    if sub:
        d.t(mx, y + 18, sub, 13, MUTED, KR, "middle")


def lane_chip(key, y, txt, c, w=204):
    x = LX[key]
    h = 26
    d.o.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    d.tone(x - w // 2, y - h // 2, w, h, c, r=4, op="18", sw=1.1)
    sz = 13 if is_kr(txt) else 11
    d.t(x, y + 4, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


# --- Region 1: proxy_buffering on ---
msg("client", "nginx", "A1 시작: GET /report", 216, INFO, "info")
msg("nginx", "upstream", "A2 요청 전달", 252, INFO, "info")
msg(
    "upstream",
    "nginx",
    "A3 전체 응답 (예: 50ms)",
    296,
    OK,
    "ok",
    dash="4 3",
    sub="proxy_buffers · 디스크 스필 저장",
)
lane_chip("upstream", 344, "50ms 만에 워커 복귀", OK, w=188)
msg(
    "nginx",
    "client",
    "A4 느린 전달 (예: 15s)",
    360,
    WARN,
    "warn",
    dash="4 3",
    sub="Nginx 가 15s 지연 흡수",
)

# --- Region 2: proxy_buffering off / X-Accel-Buffering: no ---
msg("client", "nginx", "B1 시작: GET /events", 456, INFO, "info")
msg("nginx", "upstream", "B2 요청 전달", 492, INFO, "info")
msg(
    "upstream",
    "nginx",
    "B3 헤더 + 4k/8k 청크",
    540,
    ACC,
    "acc",
    dash="4 3",
    sub="헤더·1회 청크용 (버퍼 유지)",
)
msg(
    "nginx",
    "client",
    "B4 즉시 플러시 (SSE)",
    584,
    INFO,
    "info",
    dash="4 3",
    sub="비버퍼링 즉시 전달(논블로킹)",
)
stalled_msg(
    "client",
    "nginx",
    "B5 TCP ACK 정체",
    628,
    BAD,
    sub="다운스트림 쓰기 막힘",
)
msg(
    "nginx",
    "upstream",
    "B6 recv() 중단 (배압)",
    668,
    BAD,
    "bad",
    dash="4 3",
    sub="업스트림 송신 버퍼 포화",
)
lane_chip("upstream", 708, "15s 내내 워커 점유", BAD, w=192)

# 6. Legend (5색 전부 선언, OK 는 워커 조기 복귀 전용)
d.legend(
    LEG_Y,
    [
        ("요청·플러시", INFO),
        ("워커 복귀", OK),
        ("지연 흡수", WARN),
        ("청크(Focal)", ACC),
        ("배압·점유", BAD),
    ],
)

out_path = ASSETS / "01-12.buffering-on-vs-off.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
