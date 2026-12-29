#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""04-01 Squid ACL과 http_access 순차 평가(Paired policy-evaluation traces).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 784
LEG_Y = 740
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 04-01 · FLOWCHART",
    "ACL과 http_access 첫 일치 순차 평가 흐름",
    "요청 A(192.168.0.10→google.com:443), B(192.168.0.10→naver.com:443), C(192.168.0.10→site:8080)가 "
    "!Safe_ports, CONNECT !SSL_ports, net_full, net_wl AND wl_domains, deny all 규칙을 위에서 아래로 "
    "평가하며 첫 일치 지점에서 중단돼 TCP_TUNNEL/200 또는 TCP_DENIED/403으로 갈리는 흐름입니다.",
    lead="추적 요청 — A: 192.168.0.10→google.com:443 · B: 192.168.0.10→naver.com:443 · C: 192.168.0.10→site:8080",
)


def oval(x, y, w, h, line1, line2=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2 is None:
        sz = 13 if is_kr(line1) else 12
        d.t(x + w / 2, y + h / 2 + 5, line1, sz, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        sz1 = 13 if is_kr(line1) else 12
        sz2 = 13 if is_kr(line2) else 12
        d.t(x + w / 2, y + 20, line1, sz1, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 40, line2, sz2, MUTED, KR if is_kr(line2) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2 is None:
        sz = 13 if is_kr(line1) else 12
        d.t(cx, cy + 5, line1, sz, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        sz1 = 13 if is_kr(line1) else 12
        sz2 = 13 if is_kr(line2) else 12
        d.t(cx, cy - 4, line1, sz1, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 16, line2, sz2, MUTED, KR if is_kr(line2) else MONO, "middle")


# Spine x = 244 (diamond hw=136 -> left 108, right 380)
# Right exit arrows: 380 -> 516 (len = 136); vertical arrows: len = 44 (ratio 3.09 < 4)
# Outcome column: x = 516..844 (w = 328)
CX = 244
HW, HH = 136, 40
RX, RW = 516, 328
MX = (CX + HW + RX) // 2  # 448

# 1. Orthogonal connectors (all horizontal or vertical)
d.arrow([(CX, 140), (CX, 184)], INFO, "info", 1.5)
d.arrow([(CX, 264), (CX, 308)], INFO, "info", 1.5)
d.arrow([(CX, 388), (CX, 432)], INFO, "info", 1.5)
d.arrow([(CX, 512), (CX, 556)], INFO, "info", 1.5)
d.arrow([(CX, 636), (CX, 680)], BAD, "bad", 1.5)

d.arrow([(CX + HW, 224), (RX, 224)], BAD, "bad", 1.5, dash="5 3")
d.arrow([(CX + HW, 348), (RX, 348)], BAD, "bad", 1.5, dash="5 3")
d.arrow([(CX + HW, 472), (RX, 472)], OK, "ok", 1.5)
d.arrow([(CX + HW, 596), (RX, 596)], OK, "ok", 1.6)
d.arrow([(CX + HW, 700), (RX, 700)], BAD, "bad", 1.5)

# 2. Shapes
# Start oval (y=96..140)
oval(104, 96, 280, 44, "시작: 3개 요청 평가", c=INFO, sw=1.2)

# Rule 1: deny !Safe_ports (cy=224, y=184..264)
diamond(CX, 224, HW, HH, "1 !Safe_ports", c=INFO)
oval(RX, 200, RW, 48, "TCP_DENIED/403", "C 즉시 차단", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Rule 2: deny CONNECT !SSL_ports (cy=348, y=308..388)
diamond(CX, 348, HW, HH, "2 CONNECT !SSL", c=INFO)
oval(RX, 324, RW, 48, "TCP_DENIED/403", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Rule 3: allow net_full (cy=472, y=432..512)
diamond(CX, 472, HW, HH, "3 net_full", "10.10.10.0/24", c=INFO)
oval(RX, 448, RW, 48, "TCP_TUNNEL/200", c=OK, fill=f"{OK}14", sw=1.2, title_c=OK)

# Rule 4: allow net_wl wl_domains — FOCAL 1 (cy=596, y=556..636)
diamond(CX, 596, HW, HH, "4 net_wl AND wl", "첫 분기점", c=ACC, fill=f"{ACC}14", sw=1.6, title_c=ACC)
oval(RX, 572, RW, 48, "TCP_TUNNEL/200", "A 허용", c=OK, fill=f"{OK}14", sw=1.4, title_c=OK)

# Rule 5: deny all (step rect y=680..720, h=40, center=700)
d.box(108, 680, 272, 40, PAPER2, BAD, 1.2)
d.t(CX, 705, "5 deny all", 12, BAD, MONO, "middle", 600)
oval(RX, 676, RW, 48, "TCP_DENIED/403", "B 차단", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# 3. Connector labels (vertical labels left/right clear of spine; horizontal labels above arrow)
d.t(CX + 12, 166, "A·B·C", 12, INFO, MONO, "start", 600)
d.t(CX + 12, 290, "A·B 통과", 13, INFO, KR, "start", 600)
d.t(CX + 12, 414, "A·B :443", 12, INFO, MONO, "start", 600)
d.t(CX + 12, 538, "A·B 건너뜀", 13, INFO, KR, "start", 600)
d.t(CX + 12, 662, "B naver", 12, BAD, MONO, "start", 600)

d.t(MX, 212, "C :8080", 12, BAD, MONO, "middle", 600)
d.t(MX, 336, "비443", 13, BAD, KR, "middle", 600)
d.t(MX, 460, "관리 대역", 13, OK, KR, "middle", 600)
d.t(MX, 584, "A google", 12, OK, MONO, "middle", 600)
d.t(MX, 688, "잔여 차단", 13, BAD, KR, "middle", 600)

# 4. Legend
d.legend(
    LEG_Y,
    [
        ("순차 평가", INFO),
        ("첫 분기점 (focal)", ACC),
        ("허용 (200)", OK),
        ("차단 (403)", BAD),
    ],
)

out_path = ASSETS / "04-01.acl-first-match-flow.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
