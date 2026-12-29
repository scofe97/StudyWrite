#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""01-05 TLS Termination vs TLS Passthrough 상하 트랙 데이터 흐름 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 480
LEG_Y = 428
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-05 · DATA-FLOW",
    "TLS 종단과 TLS 통과 데이터 흐름 비교",
    "클라이언트(198.51.100.10)가 api.example.com:443 으로 접속할 때, 위 트랙은 L7 프록시가 인증서로 복호화해 "
    "평문 HTTP와 X-Forwarded-For를 백엔드(:8080)에 넘기는 TLS 종단 경로를, 아래 트랙은 L4 프록시가 ClientHello의 "
    "SNI만 엿본 뒤 암호문을 그대로 백엔드(:8443)에 전달해 백엔드가 직접 TLS를 종단하는 통과 경로를 비교합니다.",
    lead="시작: 클라이언트(198.51.100.10)가 api.example.com:443 으로 접속할 때 복호화 위치와 전달 내용 차이",
)


def draw_node(x, y, w, h, title, line1, line2, stroke=RULE, fill=PAPER2, sw=1.1, title_c=INK, l1_c=MUTED, l2_c=MUTED):
    d.box(x, y, w, h, fill, stroke, sw)
    cx = x + w // 2
    d.t(cx, y + 24, title, 13, title_c, KR if is_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 48, line1, 13 if is_kr(line1) else 12, l1_c, KR if is_kr(line1) else MONO, "middle")
    d.t(cx, y + 70, line2, 13 if is_kr(line2) else 12, l2_c, KR if is_kr(line2) else MONO, "middle")


def edge_label(cx, y, txt, c):
    kr = is_kr(txt)
    sz = 13 if kr else 11
    d.t(cx, y, txt, sz, c, KR if kr else MONO, "middle", 600)


# Vertical track column divider & horizontal separator between Track A and Track B
d.line(116, 96, 116, 412, RULE, 0.9)
d.line(12, 256, 948, 256, RULE, 0.9)

# Track labels (left column, cx = 64)
d.t(64, 152, "TRACK A", 11, WARN, MONO, "middle", 600)
d.t(64, 176, "TLS 종단", 13, INK, KR, "middle", 600)
d.t(64, 198, "L7 복호화", 13, MUTED, KR, "middle")

d.t(64, 312, "TRACK B", 11, OK, MONO, "middle", 600)
d.t(64, 336, "TLS 통과", 13, INK, KR, "middle", 600)
d.t(64, 358, "L4 중계", 13, MUTED, KR, "middle")

# Shared horizontal box positions (all multiples of 4)
# Box1: 132..284 (w=152), Gap1: 284..404 (120px, cx=344)
# Box2: 404..604 (w=200), Gap2: 604..736 (132px, cx=670)
# Box3: 736..936 (w=200)
X1, W1 = 132, 152
X2, W2 = 404, 200
X3, W3 = 736, 200
BH = 88

# ==============================================================================
# TRACK A: TLS Termination (L7 Proxy decrypts -> Plain HTTP -> Backend :8080)
# ==============================================================================
YA = 132
MYA = YA + BH // 2  # 176

# Arrows drawn BEFORE boxes (z-order rule)
d.arrow([(X1 + W1, MYA), (X2, MYA)], INFO, "info", 1.6)
d.arrow([(X2 + W2, MYA), (X3, MYA)], WARN, "warn", 1.6)

draw_node(X1, YA, W1, BH, "클라이언트", "198.51.100.10", "HTTPS :443", stroke=INFO)
draw_node(
    X2, YA, W2, BH,
    "L7 프록시 (종단)", "인증서 · 키 보유", "복호화 · 경로 라우팅",
    stroke=WARN, fill=f"{WARN}10", sw=1.3, title_c=WARN, l1_c=INK,
)
draw_node(X3, YA, W3, BH, "백엔드 :8080", "192.0.2.20", "HTTP 직접 처리", stroke=INFO)

edge_label(344, MYA - 14, "A1 TLS 암호문", INFO)
edge_label(670, MYA - 14, "A2 평문 HTTP", WARN)
d.t(670, MYA + 22, "GET /v1 · XFF", 11, MUTED, MONO, "middle")

# ==============================================================================
# TRACK B: TLS Passthrough (L4 Proxy peeks SNI -> Ciphertext -> Backend :8443)
# ==============================================================================
YB = 292
MYB = YB + BH // 2  # 336

# Arrows drawn BEFORE boxes
d.arrow([(X1 + W1, MYB), (X2, MYB)], INFO, "info", 1.6)
d.arrow([(X2 + W2, MYB), (X3, MYB)], OK, "ok", 1.6)

draw_node(X1, YB, W1, BH, "클라이언트", "198.51.100.10", "ClientHello", stroke=INFO)

# FOCAL 1: L4 Proxy SNI peek without decryption
d.tone(X2, YB, W2, BH, ACC, r=6, op="14", sw=1.6)
d.t(X2 + W2 // 2, YB + 24, "L4 프록시 (통과)", 13, ACC, KR, "middle", 600)
d.t(X2 + W2 // 2, YB + 48, "SNI api.example.com", 12, INK, MONO, "middle", 600)
d.t(X2 + W2 // 2, YB + 70, "복호화 · 헤더 불가", 13, MUTED, KR, "middle")

draw_node(
    X3, YB, W3, BH,
    "백엔드 :8443", "192.0.2.20", "인증서 · TLS 종단",
    stroke=OK, fill=f"{OK}10", sw=1.3, title_c=OK, l1_c=INK,
)

edge_label(344, MYB - 14, "B1 SNI 엿보기", INFO)
edge_label(670, MYB - 14, "B2 암호문 전달", OK)
d.t(670, MYB + 22, "경로 비가시", 13, MUTED, KR, "middle")

# Legend
d.legend(
    LEG_Y,
    [
        ("클라이언트 연결", INFO),
        ("L7 복호화 · 평문 전달", WARN),
        ("L4 SNI peek (focal)", ACC),
        ("종단 간 암호문 · 백엔드 종단", OK),
    ],
)

out_path = ASSETS / "01-05.termination-vs-passthrough.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
