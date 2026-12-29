# 타입 스펙: type-data-flow
# 사실 출처: portal-tunnel (129b6de5)
#   portal/transport/quic_backhaul.go:21,49,211,300
#   portal/transport/datagram_relay.go:29,132,197,268,291
#   portal/transport/datagram_session.go:18,43,116,148,187
#   types/transport.go:10-18,41
#   sdk/proxy.go:379,443,489
#   e2e/udp_test.go:16, e2e/udp_limits_test.go:15,56
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import D, PAPER2, INK, MUTED, RULE, OK, WARN, INFO, ACC, KR, MONO

W, H = 920, 504
d = D(
    W,
    H,
    "PORTAL-TUNNEL · UDP QUIC DATAGRAM DATA FLOW",
    "UDP 전용 포트와 단일 QUIC DATAGRAM 백홀 경로",
    "두 외부 UDP 송신자를 Flow ID로 다중화해 단일 QUIC DATAGRAM 백홀로 나르고 leaseDone 키로 로컬 소켓을 격리하는 경로",
    lead="단일 QUIC 백홀 위에서 Flow ID 다중화와 1238B 상한, leaseDone 소켓 격리가 함께 동작합니다",
)

# 5단계 열 헤더
COLS = [
    ("1 송신자", 24, 132, False),
    ("2 Relay 포트", 188, 152, False),
    ("3 QUIC 백홀", 372, 176, True),
    ("4 Tunnel 세션", 580, 160, False),
    ("5 로컬 대상", 772, 124, False),
]

for title, x, w, is_focal in COLS:
    fill = f"{ACC}14" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    tc = ACC if is_focal else INK
    d.box(x, 104, w, 32, fill, stroke, 1.4 if is_focal else 1.0)
    d.t(x + w // 2, 124, title, 12, tc, KR, "middle", 600)

Y_A = 160
Y_B = 304
H_LANE = 104
H_SPAN = (Y_B + H_LANE) - Y_A  # 248

# 1열: 외부 송신자 A·B
d.box(24, Y_A, 132, H_LANE, PAPER2, INFO, 1.1)
d.t(90, Y_A + 42, "송신자 A", 13, INFO, KR, "middle", 600)
d.t(90, Y_A + 70, "UDP :28000", 12, INK, MONO, "middle")

d.box(24, Y_B, 132, H_LANE, PAPER2, WARN, 1.1)
d.t(90, Y_B + 42, "송신자 B", 13, WARN, KR, "middle", 600)
d.t(90, Y_B + 70, "UDP :28000", 12, INK, MONO, "middle")

# 2열: RelayDatagram Flow ID 매핑
d.box(188, Y_A, 152, H_LANE, PAPER2, INFO, 1.1)
d.t(264, Y_A + 30, "RelayDatagram", 12, INFO, MONO, "middle", 600)
d.t(264, Y_A + 54, "flow_id=1", 12, INK, MONO, "middle")
d.t(264, Y_A + 78, "유휴 5분", 12, MUTED, KR, "middle")

d.box(188, Y_B, 152, H_LANE, PAPER2, WARN, 1.1)
d.t(264, Y_B + 30, "RelayDatagram", 12, WARN, MONO, "middle", 600)
d.t(264, Y_B + 54, "flow_id=2", 12, INK, MONO, "middle")
d.t(264, Y_B + 78, "신규 64/s", 12, MUTED, KR, "middle")

# 3열 (Focal): 단일 QUIC DATAGRAM 백홀 (두 흐름 공유)
d.box(372, Y_A, 176, H_SPAN, f"{ACC}14", ACC, 1.4)
d.t(460, Y_A + 40, "QUIC DATAGRAM", 13, ACC, MONO, "middle", 600)
d.t(460, Y_A + 72, "ALPN portal-tunnel", 11, INK, MONO, "middle")
d.t(460, Y_A + 108, "[flowID][payload]", 12, INK, MONO, "middle")
d.t(460, Y_A + 148, "≤1238B · 초과 드롭", 12, ACC, KR, "middle", 600)
d.t(460, Y_A + 188, "UDP :18443 공유", 12, MUTED, KR, "middle")
d.t(460, Y_A + 216, "재전송 없음", 12, MUTED, KR, "middle")

# 4열: Tunnel DatagramSession + udpFlowManager 격리
d.box(580, Y_A, 160, H_LANE, PAPER2, OK, 1.1)
d.t(660, Y_A + 30, "DatagramSession", 12, OK, MONO, "middle", 600)
d.t(660, Y_A + 54, "(1,…,leaseDone)", 12, INK, MONO, "middle")
d.t(660, Y_A + 78, "로컬 소켓", 12, MUTED, KR, "middle")

d.box(580, Y_B, 160, H_LANE, PAPER2, OK, 1.1)
d.t(660, Y_B + 30, "DatagramSession", 12, OK, MONO, "middle", 600)
d.t(660, Y_B + 54, "(2,…,leaseDone)", 12, INK, MONO, "middle")
d.t(660, Y_B + 78, "교체 격리", 12, MUTED, KR, "middle")

# 5열: 로컬 UDP 서비스 (단일 대상)
d.box(772, Y_A, 124, H_SPAN, PAPER2, RULE, 1.0)
d.t(834, Y_A + 92, "로컬 대상", 13, INK, KR, "middle", 600)
d.t(834, Y_A + 120, "UDP :19002", 12, OK, MONO, "middle")
d.t(834, Y_A + 152, "흐름별 응답", 12, MUTED, KR, "middle")

# 순방향(요청) 및 역방향(응답) 직각 화살표 — 열 간격 32px 통일
gaps = [(156, 188), (340, 372), (548, 580), (740, 772)]
for y_box, req_c, req_m in [(Y_A, INFO, "info"), (Y_B, WARN, "warn")]:
    y_fwd = y_box + 36
    y_rev = y_box + 72
    for x1, x2 in gaps:
        d.arrow([(x1, y_fwd), (x2, y_fwd)], req_c, req_m, 1.4)
        d.arrow([(x2, y_rev), (x1, y_rev)], OK, "ok", 1.3)

d.legend(440, [
    ("Flow 1 요청", INFO),
    ("Flow 2 요청", WARN),
    ("역방향 응답", OK),
    ("QUIC 백홀 (Focal)", ACC),
])

out = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "01-02.udp-quic-path.svg"))
d.save(out)
print(f"saved: {out}")
