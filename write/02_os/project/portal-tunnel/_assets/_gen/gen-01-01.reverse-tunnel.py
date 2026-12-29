# 사실 출처: gosuda/portal-tunnel 129b6de5 · sdk/listener.go:37(defaultReadyTarget=2) · portal/server.go:968-1049 · report-agy-pt-measure-20261229.md 시나리오 1
# 타입 스펙: type-architecture
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 480
d = D(
    W, H,
    "PORTAL-TUNNEL · LOCAL TOPOLOGY & TLS BOUNDARY",
    "단일 포트 :18443 기동과 역방향 터널 경로",
    "로컬 portal expose 가 단일 포트 :18443 릴레이로 사전 연결 2개를 열고, 외부 HTTPS 요청은 암호문 상태로 통과해 로컬에서 종단됩니다.",
    "시작: portal expose 기동 · 번호(1~4)는 사전 연결부터 로컬 평문 중계 순서"
)


def zone(x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="rgba(245,245,245,0.02)" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 22, label, 12, MUTED, KR, "start", 600)


# 1. 실행·신뢰 경계 구획 (z-order: zones -> arrows -> nodes)
zone(16, 96, 344, 320, "사설망 · 로컬 호스트")
zone(376, 96, 140, 320, "경계 · NAT")
zone(532, 96, 372, 320, "릴레이 :18443 · 외부")

# 노드 좌표 (4px 격자, 127.0.0.1:18080·demo.localhost 여백 확보)
LOC_X, LOC_Y, LOC_W, LOC_H = 28, 176, 124, 112
TUN_X, TUN_Y, TUN_W, TUN_H = 212, 148, 136, 236
NAT_X, NAT_Y, NAT_W, NAT_H = 396, 220, 100, 128
REL_X, REL_Y, REL_W, REL_H = 544, 148, 140, 236
CLI_X, CLI_Y, CLI_W, CLI_H = 768, 176, 124, 136

# 2. 화살표 연결선 (직각·수평만 사용)
# 차단된 인바운드 직접 진입 시도 (y = 156, 구획 제목 y=118 과 충분히 이격)
d.path("M 504 156 L 456 156", BAD, 1.3, dash="4 4")
d.t(446, 160, "✕", 14, BAD, MONO, "middle", 600)
d.t(446, 144, "직접 진입 차단", 12, BAD, KR, "middle")

# 1. 터널 -> 릴레이 사전 아웃바운드 연결 (NAT 아래 y = 372)
d.arrow([(TUN_X + TUN_W, 372), (REL_X, 372)], OK, "ok", 1.6)
d.t(446, 398, "1 outbound x2", 11, OK, MONO, "middle", 600)

# 2. 외부 클라이언트 -> 릴레이 공개 요청 (y = 240)
d.arrow([(CLI_X, 240), (REL_X + REL_W, 240)], INFO, "info", 1.6)
d.t(726, 224, "2 TLS SNI", 11, INFO, MONO, "middle", 600)

# 3. 릴레이 -> 터널 암호문 브리지 (NAT 위 y = 200)
d.arrow([(REL_X, 200), (TUN_X + TUN_W, 200)], ACC, "acc", 1.8)
d.t(446, 186, "3 암호문 전달", 12, ACC, KR, "middle", 600)

# 4. 터널 -> 로컬 서비스 평문 중계 (y = 232)
d.arrow([(TUN_X, 232), (LOC_X + LOC_W, 232)], INFO, "info", 1.5)
d.t(182, 216, "4 평문", 12, INFO, KR, "middle", 600)
d.t(182, 256, "HTTP", 11, INFO, MONO, "middle")

# 3. 노드 상자
# 로컬 백엔드
d.box(LOC_X, LOC_Y, LOC_W, LOC_H, PAPER2, INFO, 1.1)
d.t(LOC_X + LOC_W / 2, LOC_Y + 34, "로컬 백엔드", 13, INK, KR, "middle", 600)
d.t(LOC_X + LOC_W / 2, LOC_Y + 60, "127.0.0.1:18080", 11, MUTED, MONO, "middle")
d.t(LOC_X + LOC_W / 2, LOC_Y + 88, "HTTP 평문", 12, INFO, KR, "middle")

# Portal Tunnel (Focal Accent 1곳)
d.tone(TUN_X, TUN_Y, TUN_W, TUN_H, ACC, op="12", sw=1.5)
d.t(TUN_X + TUN_W / 2, TUN_Y + 36, "portal expose", 13, INK, MONO, "middle", 600)
d.t(TUN_X + TUN_W / 2, TUN_Y + 72, "테넌트 TLS 종단", 12, ACC, KR, "middle", 600)
d.t(TUN_X + TUN_W / 2, TUN_Y + 114, "readyTarget=2", 11, OK, MONO, "middle")
d.t(TUN_X + TUN_W / 2, TUN_Y + 154, "identity.json", 11, MUTED, MONO, "middle")
d.t(TUN_X + TUN_W / 2, TUN_Y + 194, "로컬 프록시", 12, MUTED, KR, "middle")

# NAT · 방화벽
d.box(NAT_X, NAT_Y, NAT_W, NAT_H, PAPER2, RULE, 1.0)
d.t(NAT_X + NAT_W / 2, NAT_Y + 30, "NAT·방화벽", 12, INK, KR, "middle", 600)
d.t(NAT_X + NAT_W / 2, NAT_Y + 54, "conntrack", 11, MUTED, MONO, "middle")
d.t(NAT_X + NAT_W / 2, NAT_Y + 84, "인바운드 차단", 12, BAD, KR, "middle")
d.t(NAT_X + NAT_W / 2, NAT_Y + 110, "아웃바운드 허용", 12, OK, KR, "middle")

# Relay Server
d.box(REL_X, REL_Y, REL_W, REL_H, PAPER2, INFO, 1.1)
d.t(REL_X + REL_W / 2, REL_Y + 36, "relay-server", 13, INK, MONO, "middle", 600)
d.t(REL_X + REL_W / 2, REL_Y + 72, "[::]:18443", 11, INFO, MONO, "middle")
d.t(REL_X + REL_W / 2, REL_Y + 114, "TCP·UDP 공유", 12, INFO, KR, "middle")
d.t(REL_X + REL_W / 2, REL_Y + 154, "SNI 라우터", 12, MUTED, KR, "middle")
d.t(REL_X + REL_W / 2, REL_Y + 194, "암호문 브리지", 12, MUTED, KR, "middle")

# 외부 클라이언트
d.box(CLI_X, CLI_Y, CLI_W, CLI_H, PAPER2, INFO, 1.1)
d.t(CLI_X + CLI_W / 2, CLI_Y + 36, "외부 요청", 13, INK, KR, "middle", 600)
d.t(CLI_X + CLI_W / 2, CLI_Y + 64, "curl · 브라우저", 12, MUTED, KR, "middle")
d.t(CLI_X + CLI_W / 2, CLI_Y + 98, "demo.localhost", 11, INFO, MONO, "middle")

# 범례 (하단 여유 20px 확보)
d.legend(H - 44, [
    ("테넌트 TLS 종단", ACC),
    ("사전 아웃바운드", OK),
    ("공개·로컬 트래픽", INFO),
    ("인바운드 차단", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "01-01.reverse-tunnel.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
