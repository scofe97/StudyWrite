#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""프록시 502·503·504 로그·응답 플래그 4단계 진단 결정 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 1008
LEG_Y = 960
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_width(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def oval(x, y, w, h, line1, line2=None, c=INFO, fill=PAPER2, sw=1.3, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2 is None:
        d.t(x + w / 2, y + h / 2 + 5, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        d.t(x + w / 2, y + 25, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 47, line2, 13 if is_kr(line2) else 11, MUTED, KR if is_kr(line2) else MONO, "middle")


def step_rect(x, y, w, h, line1, line2=None, line3=None, c=INFO, fill=PAPER2, sw=1.3):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line3 is not None:
        d.t(x + w / 2, y + 24, line1, 13 if is_kr(line1) else 12, INK, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 45, line2, 12 if is_kr(line2) else 11, c, KR if is_kr(line2) else MONO, "middle", 600)
        d.t(x + w / 2, y + 66, line3, 13 if is_kr(line3) else 11, MUTED, KR if is_kr(line3) else MONO, "middle")
    else:
        d.t(x + w / 2, y + 25, line1, 13 if is_kr(line1) else 12, INK, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(x + w / 2, y + 47, line2, 13 if is_kr(line2) else 11, MUTED, KR if is_kr(line2) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2, line3=None, c=INFO, fill=PAPER2, sw=1.3):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line3 is not None:
        d.t(cx, cy - 12, line1, 13 if is_kr(line1) else 12, INK, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 8, line2, 13 if is_kr(line2) else 11, MUTED, KR if is_kr(line2) else MONO, "middle")
        d.t(cx, cy + 24, line3, 13 if is_kr(line3) else 11, MUTED, KR if is_kr(line3) else MONO, "middle")
    else:
        d.t(cx, cy - 6, line1, 13 if is_kr(line1) else 12, INK, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 15, line2, 13 if is_kr(line2) else 11, MUTED, KR if is_kr(line2) else MONO, "middle")


d = D(
    W,
    H,
    "PROXY · 00-02 · 5XX TRIAGE FLOWCHART",
    "프록시 502·503·504 반환 주체와 실패 단계 분기",
    "Nginx, Envoy, HAProxy 다단 경로에서 502·503·504 발생 시 1단계 반환 주체(1a 아니오: Envoy via_upstream 및 flag -, "
    "1b 예: Nginx ua='-'·error.log·HAProxy <NOSRV>)를 가른 뒤, 2단계 선택·연결·큐 실패(no live·111·UF·UH·SC·sC·sQ·PC), "
    "3단계 헤더 수신 전 단절·초과(prematurely·104·UC·UPE·SH·PH·too big), 4단계 응답 대기 초과(reading header 110·UT·sH) "
    "및 그 외 자체 응답(limit_req 503·NC·NR·LH·LR)으로 조치 트랙을 나누는 결정 흐름도.",
    lead=None,
)
# 부제(한 줄 요약)를 폭 960 기준 1.3%(12.5px) 이상인 13px 로 배치 (dd-prose-check HEADER_Y_MAX=88 이내)
d.t(12, 74, "시작: 502·503·504 로그·플래그를 반환 주체부터 확인해 자체 생성 트랙으로 분기합니다.", 13, MUTED, KR, "start")


def legend_13(y, items):
    from dd import RULE, SOFT
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
        x += 20 + int(text_width(lab, 13)) + 24


d.legend = legend_13

# Balanced 2-column geometry (W=960, left margin 48, right margin 48, all coords % 4 == 0)
# Left decision spine: CX=220, diamond hw=172 -> x=48..392, hh=56
# Gap (horizontal arrows & labels): x=392..552 (w=160, mid=472)
# Right track boxes: RX=552, RW=360 -> x=552..912
CX, HW, HH = 220, 172, 56
RX, RW = 552, 360

# 1. Orthogonal arrows (drawn before shapes)
# Vertical spine arrows
d.arrow([(CX, 144), (CX, 196)], INFO, "info", 1.5)
d.arrow([(CX, 308), (CX, 380)], ACC, "acc", 1.5)
d.arrow([(CX, 492), (CX, 544)], WARN, "warn", 1.5)
d.arrow([(CX, 656), (CX, 708)], BAD, "bad", 1.5)
d.arrow([(CX, 820), (CX, 868)], MUTED, "ar", 1.5, dash="5 3")

# Horizontal branch arrows (len=160)
d.arrow([(CX + HW, 252), (RX, 252)], OK, "ok", 1.5, dash="5 3")
d.arrow([(CX + HW, 436), (RX, 436)], WARN, "warn", 1.5)
d.arrow([(CX + HW, 600), (RX, 600)], BAD, "bad", 1.5)
d.arrow([(CX + HW, 764), (RX, 764)], INFO, "info", 1.5)

# 2. Nodes (oval = start/end, diamond = decision, rect = action step)
oval(68, 100, 304, 44, "시작: 프록시 502 · 503 · 504 발생", c=INFO)

# Single focal decision: ACC fill 12% + stroke 1.4
diamond(CX, 252, HW, HH, "1. 프록시 자체 생성인가?", "로그·상세 코드로 주체 판별", c=ACC, fill=f"{ACC}1F", sw=1.4)
oval(RX, 220, RW, 64, "업스트림 자체 반환 5xx", "요청 ID로 앱 로그·트레이스 대조", c=OK, fill=f"{OK}14")

diamond(
    CX, 436, HW, HH,
    "2. 선택·연결·큐 실패인가?",
    "no live·111·UF·UH",
    "SC·sC·sQ·PC",
    c=WARN,
)
step_rect(
    RX, 396, RW, 80,
    "트랙 A: 선택·연결·큐 점검",
    "no live·111·UF·UH·SC·sC·sQ·PC",
    "그룹·소켓·DROP·큐·maxconn (§2~§5)",
    c=WARN,
)

diamond(
    CX, 600, HW, HH,
    "3. 헤더 전 단절·초과인가?",
    "prematurely·104·UC·UPE",
    "SH·PH·too big",
    c=BAD,
)
step_rect(
    RX, 560, RW, 80,
    "트랙 B: 단절·헤더·프로토콜 점검",
    "prematurely·104·UC·UPE·SH·PH·too big",
    "워커 종료·유휴 역전·버퍼·TLS (§2~§5)",
    c=BAD,
)

diamond(CX, 764, HW, HH, "4. 응답 대기 기한 초과인가?", "reading header 110·UT·sH", c=INFO)
oval(RX, 732, RW, 64, "트랙 C: 앱·DB·외부 호출 지연", "스레드 풀·커넥션 풀·트레이스 (§5)", c=INFO, fill=f"{INFO}14")

oval(56, 868, 328, 64, "그 외 자체 생성 5xx·4xx (§2~§4)", "limit_req 503·NC·NR·LH·LR", c=MUTED, fill=PAPER2)

# 3. Edge labels (13px KR / 11px MONO tokens; clear of lines & boxes)
d.t(CX + 12, 174, "1 주체 확인", 13, INFO, KR, "start", 600)

d.t(CX + 12, 330, "1b 예 (자체 생성)", 13, ACC, KR, "start", 600)
d.t(CX + 12, 348, 'Nginx: ua="-" · error.log', 11, MUTED, MONO, "start")
d.t(CX + 12, 364, "HAProxy: <NOSRV>", 11, MUTED, MONO, "start")

d.t(CX + 12, 522, "2b 아니오", 13, WARN, KR, "start", 600)
d.t(CX + 12, 686, "3b 아니오", 13, BAD, KR, "start", 600)
d.t(CX + 12, 848, "4b 아니오", 13, MUTED, KR, "start", 600)

d.t(472, 240, "1a 아니오", 13, OK, KR, "middle", 600)
d.t(472, 270, "Envoy: via_upstream", 11, MUTED, MONO, "middle")
d.t(472, 286, "flag -", 11, MUTED, MONO, "middle")

d.t(472, 424, "2a 예", 13, WARN, KR, "middle", 600)
d.t(472, 588, "3a 예", 13, BAD, KR, "middle", 600)
d.t(472, 752, "4a 예", 13, INFO, KR, "middle", 600)

# 4. Legend (margin bottom = 1008 - (960 + 24) = 24 >= 16)
d.legend(
    LEG_Y,
    [
        ("핵심 판별", ACC),
        ("업스트림 반환", OK),
        ("선택·연결·큐", WARN),
        ("단절·헤더 초과", BAD),
        ("시작·응답 지연", INFO),
    ],
)

out = ASSETS / "00-02.proxy-5xx-triage-tree.svg"
d.save(str(out))
print(f"Wrote {out}")
