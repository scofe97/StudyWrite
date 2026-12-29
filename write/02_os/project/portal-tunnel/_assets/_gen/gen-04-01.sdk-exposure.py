# 사실 출처: gosuda/portal-tunnel 129b6de5 · sdk/expose.go:90-125,203,254,285,999-1022,1247 · sdk/listener.go:35-37,178,564-689 · sdk/http.go:24-53 · sdk/proxy.go:21,30-41,107,158
# 타입 스펙: type-architecture
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 508
d = D(
    W, H,
    "ARCHITECTURE · PORTAL SDK MULTI-RELAY EXPOSURE",
    "다중 릴레이 통합과 net.Listener 로컬 전달",
    "세 릴레이의 리버스 세션을 개별 listener가 받아 Exposure의 단일 accepted 채널과 Accept로 합친 뒤 RunHTTP 또는 Proxy로 전달한다",
    lead="시작: sdk.Expose 다중 릴레이 등록 · 개별 listener(슬롯 2·키리스 종단)가 accepted 큐로 수렴해 net.Listener로 노출됩니다",
)


def zone(x, y, w, h, label, c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="rgba(245,245,245,0.02)" stroke="{c}" stroke-width="1.0" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 22, label, 12, MUTED, KR, "start", 600)


def badge(x, y, txt, c):
    bw = 28 if len(txt) >= 2 else 24
    d.o.append(
        f'<rect x="{x - bw // 2}" y="{y - 9}" width="{bw}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(x, y + 4, txt, 11, c, MONO, "middle", 600)


# 1. 신뢰·실행 구획 3종 (4px 격자, 44~48px 복도 확보)
zone(16, 96, 176, 344, "외부 릴레이", INFO)
zone(236, 96, 388, 344, "SDK Exposure", ACC)
zone(672, 96, 232, 344, "로컬 소비", OK)

# 좌표 기준
RY = [136, 236, 336]  # Relay / listener 3행 (h=76, stride=100)
NH = 76
RX, RW = 28, 152       # Relay: 28..180
LX, LW = 252, 144      # listener: 252..396
QX, QW = 456, 152      # accepted / Accept(): 456..608 (내부 복도 396..456 = 60px)
AX, AW = 688, 200      # RunHTTP / Proxy: 688..888

# 2. 직각 화살표 (노드보다 먼저 그려 z-order 유지)
# 1: Relay A/B/C -> listener A/B/C (72px 수평)
for y in RY:
    ym = y + NH // 2
    d.arrow([(RX + RW, ym), (LX, ym)], INFO, "info", 1.4)

# 2: listener A/B/C -> accepted 큐 (A 수평 60px, B/C 직각 버스 x=428)
BUS_X = 428
d.arrow([(LX + LW, RY[0] + 38), (QX, RY[0] + 38)], OK, "ok", 1.4)
d.arrow([(LX + LW, RY[1] + 38), (BUS_X, RY[1] + 38), (BUS_X, 208), (QX, 208)], OK, "ok", 1.4)
d.arrow([(LX + LW, RY[2] + 38), (BUS_X, RY[2] + 38), (BUS_X, 232), (QX, 232)], OK, "ok", 1.4)

# 3: accepted 큐 -> Exposure.Accept() (수직 60px, Focal 출력)
QCX = QX + QW // 2
d.arrow([(QCX, 252), (QCX, 312)], ACC, "acc", 1.6)

# 4a: Accept() -> sdk.RunHTTP (복도 x=648 직각 상승)
COR2_X = 648
d.arrow([(QX + QW, 344), (COR2_X, 344), (COR2_X, 194), (AX, 194)], OK, "ok", 1.5)

# 4b: Accept() -> sdk.Proxy (수평 80px)
d.arrow([(QX + QW, 380), (AX, 380)], WARN, "warn", 1.5)

# 3. 노드 배치 — 외부 릴레이
for i, name in enumerate(("Relay A", "Relay B", "Relay C")):
    y = RY[i]
    d.box(RX, y, RW, NH, PAPER2, INFO, 1.1, r=6)
    d.t(RX + RW // 2, y + 32, name, 13, INFO, MONO, "middle", 600)
    d.t(RX + RW // 2, y + 54, "0x02 TLS", 12, MUTED, MONO, "middle")

# 4. 노드 배치 — SDK Exposure
for i, code in enumerate(("A", "B", "C")):
    y = RY[i]
    d.box(LX, y, LW, NH, PAPER2, OK, 1.1, r=6)
    d.t(LX + LW // 2, y + 32, f"listener {code}", 12, INK, MONO, "middle", 600)
    d.t(LX + LW // 2, y + 54, "슬롯 2", 12, MUTED, KR, "middle")

# Focal 노드: accepted 채널 (1곳)
d.tone(QX, 136, QW, 116, ACC, r=6, op="1C", sw=1.6)
d.t(QCX, 166, "accepted 큐", 13, ACC, KR, "middle", 600)
d.t(QCX, 192, "버퍼 12 (명시 3)", 12, INK, KR, "middle")
d.t(QCX, 216, "chan net.Conn", 11, MUTED, MONO, "middle")
d.t(QCX, 238, "stateChanged", 11, MUTED, MONO, "middle")

# Exposure.Accept()
d.box(QX, 312, QW, 100, PAPER2, OK, 1.2, r=6)
d.t(QCX, 344, "Accept()", 13, OK, MONO, "middle", 600)
d.t(QCX, 368, "net.Listener", 12, INK, MONO, "middle")
d.t(QCX, 392, "wrapAccepted", 11, MUTED, MONO, "middle")

# 5. 노드 배치 — 로컬 소비
d.box(AX, 136, AW, 116, PAPER2, OK, 1.2, r=6)
d.t(AX + AW // 2, 166, "sdk.RunHTTP", 13, OK, MONO, "middle", 600)
d.t(AX + AW // 2, 192, "인프로세스 HTTP", 12, INK, KR, "middle")
d.t(AX + AW // 2, 216, "https 보정", 12, MUTED, KR, "middle")
d.t(AX + AW // 2, 238, "신원 헤더 제거", 12, MUTED, KR, "middle")

d.box(AX, 296, AW, 116, PAPER2, WARN, 1.2, r=6)
d.t(AX + AW // 2, 326, "sdk.Proxy", 13, WARN, MONO, "middle", 600)
d.t(AX + AW // 2, 352, "L4 TCP·UDP 전달", 12, INK, KR, "middle")
d.t(AX + AW // 2, 376, "TCP 상한 128", 12, WARN, KR, "middle")
d.t(AX + AW // 2, 398, "127.0.0.1", 11, MUTED, MONO, "middle")

# 6. 순서 번호 배지 (선·경계와 ≥10px 여유 확보)
badge(214, 174, "1", INFO)
badge(428, 174, "2", OK)
badge(QCX, 282, "3", ACC)
badge(COR2_X, 268, "4a", OK)
badge(COR2_X, 380, "4b", WARN)

# 7. 범례 (하단 여유 26px)
d.legend(H - 48, [
    ("외부 릴레이", INFO),
    ("리스너·HTTP", OK),
    ("통합 큐 (Focal)", ACC),
    ("로컬 L4 프록시", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "04-01.sdk-exposure.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
