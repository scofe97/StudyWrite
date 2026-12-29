#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""04-02 Dante 2단계 규칙(client·socks) 평가 흐름(Paired policy-evaluation traces).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 800
LEG_Y = 756
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 04-02 · FLOWCHART",
    "Dante 2단계 규칙(client·socks) 순차 평가 흐름",
    "요청 A(192.168.0.10→외부:443 TCP), B(10.0.0.5→외부:443), C(192.168.0.10→172.16.0.5:3306)가 "
    "1관문 client pass(접속 대역 판정), SOCKS5 인증 협상(socksmethod), 2관문 socks block·socks pass"
    "(목적지·명령 판정), 기본 거부를 차례로 거치며 허용과 차단으로 갈리는 흐름입니다. "
    "UDP 응답은 from·to가 반전된 별도 udpreply 규칙으로 평가됩니다.",
    lead="추적 요청 — A: 192.168.0.10→외부:443 · B: 10.0.0.5→외부:443 · C: 192.168.0.10→차단 대역",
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


# Spine x = 244 (diamond hw=156 -> left 88, right 400)
# Right exit arrows: 400 -> 516 (len = 116); vertical arrows: len = 44..48 (ratio <= 2.64 < 4)
# Outcome column: x = 516..844 (w = 328)
CX = 244
HW, HH = 156, 40
RX, RW = 516, 328
MX = (CX + HW + RX) // 2  # 458

# 1. Orthogonal connectors (all horizontal or vertical)
d.arrow([(CX, 140), (CX, 184)], INFO, "info", 1.5)
d.arrow([(CX, 264), (CX, 308)], INFO, "info", 1.5)
d.arrow([(CX, 360), (CX, 408)], WARN, "warn", 1.5)
d.arrow([(CX, 488), (CX, 532)], INFO, "info", 1.5)
d.arrow([(CX, 612), (CX, 656)], BAD, "bad", 1.5)

d.arrow([(CX + HW, 224), (RX, 224)], BAD, "bad", 1.5, dash="5 3")
d.arrow([(CX + HW, 448), (RX, 448)], BAD, "bad", 1.5, dash="5 3")
d.arrow([(CX + HW, 572), (RX, 572)], OK, "ok", 1.6)
d.arrow([(CX + HW, 676), (RX, 676)], BAD, "bad", 1.5)

# 2. Shapes
# Start oval (y=96..140)
oval(88, 96, 312, 44, "시작: 3개 요청 평가", c=INFO, sw=1.2)

# Gate 1: client pass (cy=224, y=184..264)
diamond(CX, 224, HW, HH, "1 client pass", "192.168.0.0/24", c=INFO)
oval(RX, 200, RW, 48, "1관문 즉시 차단", "B socks 미도달", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Step 2: SOCKS5 negotiation & auth (y=308..360, h=52)
d.box(88, 308, 312, 52, PAPER2, WARN, 1.2)
d.t(CX, 330, "2 SOCKS5 협상", 13, WARN, KR, "middle", 600)
d.t(CX, 349, "socksmethod 인증", 13, MUTED, KR, "middle")

# Gate 2a: socks block — FOCAL 1 (cy=448, y=408..488)
diamond(CX, 448, HW, HH, "3 socks block", "172.16.0.0/12", c=ACC, fill=f"{ACC}14", sw=1.6, title_c=ACC)
oval(RX, 424, RW, 48, "2관문 차단", "C 차단 대역 일치", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Gate 2b: socks pass (cy=572, y=532..612)
diamond(CX, 572, HW, HH, "4 socks pass", "connect·udpassociate", c=INFO)
oval(RX, 548, RW, 48, "external 전달", "A 허용 완료", c=OK, fill=f"{OK}14", sw=1.4, title_c=OK)

# Step 5: default deny (y=656..696, h=40, center=676)
d.box(88, 656, 312, 40, PAPER2, BAD, 1.2)
d.t(CX, 681, "5 기본 거부", 13, BAD, KR, "middle", 600)
oval(RX, 652, RW, 48, "연결 종료", "규칙 불일치 거부", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# 3. Connector labels (vertical labels right of spine; horizontal labels above arrow)
d.t(CX + 12, 166, "A·B·C", 12, INFO, MONO, "start", 600)
d.t(CX + 12, 290, "A·C 통과", 13, INFO, KR, "start", 600)
d.t(CX + 12, 388, "A·C 인증", 13, WARN, KR, "start", 600)
d.t(CX + 12, 514, "A 건너뜀", 13, INFO, KR, "start", 600)
d.t(CX + 12, 638, "불일치", 13, BAD, KR, "start", 600)

d.t(MX, 212, "B 10.0.0.5", 12, BAD, MONO, "middle", 600)
d.t(MX, 436, "C 172.16", 12, BAD, MONO, "middle", 600)
d.t(MX, 560, "A 외부:443", 13, OK, KR, "middle", 600)
d.t(MX, 664, "잔여 차단", 13, BAD, KR, "middle", 600)

# 4. Note & Legend
d.t(W / 2, 732, "※ UDP 응답은 from·to 반전(외부→내부) 별도 udpreply 규칙으로 평가", 13, MUTED, KR, "middle")
d.legend(
    LEG_Y,
    [
        ("순차 평가", INFO),
        ("협상·인증", WARN),
        ("핵심 분기 (focal)", ACC),
        ("허용", OK),
        ("차단", BAD),
    ],
)

out_path = ASSETS / "04-02.dante-two-stage-rules.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
