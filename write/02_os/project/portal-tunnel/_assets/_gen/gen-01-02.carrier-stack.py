# 타입 스펙: type-layers
# 사실 출처: portal-tunnel (129b6de5)
#   sdk/reverse_transport.go:34-39,104-125
#   portal/transport/stream_mux.go:23-24,31-55,72-86,161-225,244-294
#   portal/transport/reverse_framing.go:15-16,23,64-70
#   portal/api_server.go:499-515,529
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, INFO, KR, MONO

W, H = 920, 624
d = D(
    W,
    H,
    "PORTAL-TUNNEL · WS YAMUX CARRIER STACK",
    "브라우저 보조 캐리어 7계층 캡슐화 스택",
    "GOOS=js 브라우저 환경에서 단일 TCP 위 WebSocket과 yamux로 다중 스트림을 여는 7계층 구조",
    lead="단일 TCP 위 WebSocket·yamux 다중화와 스트림별 인증을 거쳐 마커 프레이밍으로 합류합니다",
)

# 좌측 추상화 방향 축
d.t(44, 116, "추상화 ↑", 12, MUTED, fam=KR, anchor="middle", weight=600)
d.arrow([(44, 520), (44, 128)], MUTED, "ar", 1.2)
d.t(44, 540, "물리 전송", 12, MUTED, fam=KR, anchor="middle")

LX, LW = 96, 800
layers = [
    ("L7", "마커 프레이밍", "0x01 · 0x02", "원시 TCP · TLS 바인딩", PAPER2, RULE, INK),
    ("L6", "스트림별 인증", "2B len + cap", "8 KiB 상한 · 1B 판정", PAPER2, RULE, INK),
    ("L5", "논리 스트림 N개", "net.Conn", "ready 풀 합류", PAPER2, RULE, INK),
    ("L4", "yamux 다중화", "12B 헤더", "256 KiB · 5분 타이머", f"{ACC}14", ACC, ACC),
    ("L3", "WebSocket 전송", "portal.reverse.v1", "서브프로토콜 · 바이너리", PAPER2, RULE, INK),
    ("L2", "Relay API TLS", "TLS 1.3", "릴레이 인증서 종단", PAPER2, RULE, INK),
    ("L1", "단일 TCP 소켓", "GOOS=js", "소켓 하이잭 불가", PAPER2, RULE, INK),
]

y0 = 104
h_layer = 56
gap = 8

for i, (tag, name, chip_txt, note, fill, stroke, text_col) in enumerate(layers):
    y = y0 + i * (h_layer + gap)
    is_focal = stroke == ACC
    d.box(LX, y, LW, h_layer, fill=fill, stroke=stroke, sw=1.4 if is_focal else 1.0, r=6)

    # 계층 인덱스 태그
    d.box(LX + 16, y + 14, 36, 28, fill=PAPER, stroke=stroke, sw=0.8, r=4)
    d.t(LX + 34, y + 32, tag, 12, stroke if is_focal else MUTED, fam=MONO, anchor="middle", weight=600)

    # 계층 이름
    d.t(LX + 68, y + 33, name, 14, text_col, fam=KR, anchor="start", weight=600)

    # 프로토콜 식별 칩
    d.chip(LX + 436, y + 28, chip_txt, ACC if is_focal else INFO, size=11)

    # 우측 핵심 특징
    d.t(LX + LW - 16, y + 33, note, 12, INK if is_focal else MUTED, fam=KR, anchor="end")

d.legend(564, [
    ("전송·캡슐화 계층", MUTED),
    ("yamux 다중화 (Focal)", ACC),
    ("프로토콜 칩", INFO),
])

out = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "01-02.carrier-stack.svg"))
d.save(out)
print(f"saved: {out}")
