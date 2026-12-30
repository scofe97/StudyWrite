"""프록시 3종(Nginx OSS · Envoy · HAProxy) 메트릭 노출 구조와 관측 깊이 대조 아키텍처.

# 타입 스펙: type-architecture
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED, SOFT = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT
    RULE, ACC, OK, WARN, BAD, INFO = _dd.RULE, _dd.ACC, _dd.OK, _dd.WARN, _dd.BAD, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def pill_badge(d, cx, cy, txt, col):
    w, h = 28, 18
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{cy - h // 2}" width="{w}" height="{h}" rx="9" '
        f'fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>'
    )
    d.t(cx, cy + 4, txt, 11, col, MONO, "middle", 600)


def dashed_box(d, x, y, w, h, c, r=6, sw=1.1):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{c}10" stroke="{c}" stroke-width="{sw}" stroke-dasharray="4 3"/>'
    )


def dotted_link(d, x1, y1, x2, y2, c):
    d.o.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{c}" stroke-width="1.1" stroke-dasharray="3 3"/>'
    )


W, H = 1000, 728

d = D(
    W,
    H,
    "EXPORTERS · PROXY METRICS ARCHITECTURE",
    "프록시 3종 메트릭 노출 구조와 관측 깊이",
    "Nginx OSS의 stub_status·별도 exporter·access_log 보완 경로·상용 Plus /api 분리와 Envoy 내장 /stats/prometheus, HAProxy 내장 PROMEX /metrics의 수집 구조 및 관측 깊이 대조",
    lead="별도 exporter를 거치는 Nginx OSS와 내장 엔드포인트를 쓰는 Envoy·HAProxy의 수집 경로와 한계를 대조합니다",
)

# 0. 이동 방향 및 수집 방식 안내
d.t(20, 108, "지표·로그 방향 →", 13, MUTED, KR, "start", 600)
d.t(598, 108, "Pull 15~30초 · Push", 13, MUTED, KR, "middle", 600)
d.t(842, 108, "관측 깊이 요약", 13, MUTED, KR, "middle", 600)

# 1. 존 구획 3개 (z-order: zones -> connectors -> arrows -> nodes)
Z_X, Z_W = 20, 420
d.zone(Z_X, 128, Z_W, 268, "NGINX · OSS · LOG · PLUS", size=12, c=MUTED)
d.zone(Z_X, 420, Z_W, 104, "ENVOY · /stats/prometheus", size=12, c=MUTED)
d.zone(Z_X, 544, Z_W, 104, "HAPROXY · PROMEX", size=12, c=MUTED)

# 수집기 → 우측 요약 카드 시각 연결선 (교차 없음)
dotted_link(d, 668, 236, 704, 236, BAD)
dotted_link(d, 668, 476, 704, 476, OK)
dotted_link(d, 668, 600, 704, 600, WARN)

# 2. 화살표 (박스 아래 레이어)
# Zone 1: Nginx
d.arrow([(164, 172), (228, 172)], c=INFO, m="info", sw=1.3, dash="4 3")
d.arrow([(424, 172), (528, 172)], c=INFO, m="info", sw=1.3, dash="4 3")

d.arrow([(164, 236), (228, 236)], c=BAD, m="bad", sw=1.4)
d.arrow([(424, 236), (528, 236)], c=BAD, m="bad", sw=1.4)

d.arrow([(164, 296), (228, 296)], c=INFO, m="info", sw=1.3, dash="4 3")
d.arrow([(424, 296), (528, 296)], c=INFO, m="info", sw=1.3, dash="4 3")

d.arrow([(164, 356), (228, 356)], c=INFO, m="info", sw=1.3, dash="4 3")
d.arrow([(424, 356), (528, 356)], c=INFO, m="info", sw=1.3, dash="4 3")

# Zone 2: Envoy (focal)
d.arrow([(164, 476), (228, 476)], c=ACC, m="acc", sw=1.5)
d.arrow([(424, 476), (528, 476)], c=ACC, m="acc", sw=1.5)

# Zone 3: HAProxy
d.arrow([(164, 600), (228, 600)], c=WARN, m="warn", sw=1.4)
d.arrow([(424, 600), (528, 600)], c=WARN, m="warn", sw=1.4)

# 화살표 위 병렬 번호 배지 (PAPER 배경으로 선 가림, 테두리 충돌 없음)
pill_badge(d, 196, 172, "N3", INFO)
pill_badge(d, 196, 236, "N1", BAD)
pill_badge(d, 476, 236, "N2", BAD)
pill_badge(d, 196, 296, "N4", INFO)
pill_badge(d, 196, 356, "N5", INFO)
pill_badge(d, 196, 476, "E1", ACC)
pill_badge(d, 476, 476, "E2", ACC)
pill_badge(d, 196, 600, "H1", WARN)
pill_badge(d, 476, 600, "H2", WARN)

# Push 보조 표기 (Alloy -> Loki)
d.t(476, 162, "Push", 11, INFO, MONO, "middle", 600)

# 3. Zone 1 노드 (Nginx OSS 워커 + 상용 Plus 분리)
d.box(32, 148, 132, 172, PAPER2, RULE, 1.0)
d.t(98, 176, "JSON access_log", 11, INFO, MONO)
d.t(98, 228, "Nginx OSS 워커", 13, INK, KR, "middle", 600)
d.t(98, 248, "/stub_status", 11, BAD, MONO)
d.t(98, 300, "access_log", 11, INFO, MONO)

dashed_box(d, 228, 148, 196, 48, INFO, r=6, sw=1.1)
d.t(326, 168, "Alloy", 12, INFO, MONO, "middle", 600)
d.t(326, 186, "JSON 로그 수집", 13, INK, KR)

d.tone(228, 212, 196, 48, BAD, r=6, op="12", sw=1.2)
d.t(326, 232, "exporter :9113", 12, BAD, MONO, "middle", 600)
d.t(326, 250, "전역 8개 지표", 13, INK, KR)

dashed_box(d, 228, 272, 196, 48, INFO, r=6, sw=1.1)
d.t(326, 292, "로그 파서", 13, INFO, KR, "middle", 600)
d.t(326, 310, "v1.11.0 정체", 13, MUTED, KR)

dashed_box(d, 32, 332, 132, 48, INFO, r=6, sw=1.1)
d.t(98, 352, "Nginx Plus", 12, INFO, MONO, "middle", 600)
d.t(98, 370, "상용 /api", 13, MUTED, KR)

dashed_box(d, 228, 332, 196, 48, INFO, r=6, sw=1.1)
d.t(326, 352, "exp --nginx.plus", 12, INFO, MONO, "middle", 600)
d.t(326, 370, "상용 L7 지표", 13, MUTED, KR)

# 4. Zone 2 노드 (Envoy — 단일 focal node)
d.box(32, 452, 132, 48, PAPER2, RULE, 1.0)
d.t(98, 472, "Envoy 워커", 13, INK, KR, "middle", 600)
d.t(98, 490, "통계·xDS·TLS", 13, MUTED, KR)

d.tone(228, 452, 196, 48, ACC, r=6, op="14", sw=1.5)
d.t(326, 472, ":15090 / :19001", 12, ACC, MONO, "middle", 600)
d.t(326, 490, "/stats/prometheus", 12, INK, MONO)

# 5. Zone 3 노드 (HAProxy)
d.box(32, 576, 132, 48, PAPER2, RULE, 1.0)
d.t(98, 596, "HAProxy 워커", 13, INK, KR, "middle", 600)
d.t(98, 614, "USE_PROMEX=1", 11, MUTED, MONO)

d.tone(228, 576, 196, 48, WARN, r=6, op="12", sw=1.2)
d.t(326, 596, "PROMEX /metrics", 12, WARN, MONO, "middle", 600)
d.t(326, 614, ":8405 · ?scope=", 12, INK, MONO)

# 6. 수집기 열 (Loki + 중립 Prometheus)
d.box(528, 148, 140, 48, PAPER2, INFO, 1.2)
d.t(598, 168, "Loki", 13, INFO, MONO, "middle", 600)
d.t(598, 186, "LogQL 집계", 13, MUTED, KR)

d.box(528, 212, 140, 412, PAPER2, RULE, 1.2)
d.t(598, 404, "Prometheus", 14, INK, MONO, "middle", 600)
d.t(598, 428, "TSDB · 경보식", 13, MUTED, KR)
d.t(598, 452, "GET /metrics", 11, MUTED, MONO)

# 7. 우측 관측 깊이 · 한계 대조 카드 (존 색과 1:1 일치)
C_X, C_W = 704, 276
d.tone(C_X, 148, C_W, 172, BAD, r=6, op="10", sw=1.1)
d.t(C_X + 12, 176, "전역 합계 · 사각지대", 13, BAD, KR, "start", 600)
d.t(C_X + 12, 206, "5xx·업스트림 지연 없음", 13, INK, KR, "start")
d.t(C_X + 12, 232, "_total 2개 누락", 13, WARN, KR, "start")
d.t(C_X + 12, 258, "파서 v1.11.0 정체", 13, MUTED, KR, "start")
d.t(C_X + 12, 284, "보완: Alloy · Loki", 13, INFO, KR, "start")

d.tone(C_X, 420, C_W, 104, OK, r=6, op="10", sw=1.1)
d.t(C_X + 12, 446, "L7 전체 · 사전 감지", 13, OK, KR, "start", 600)
d.t(C_X + 12, 470, "히스토그램 · 코드 분리", 13, INK, KR, "start")
d.t(C_X + 12, 492, "서킷 잔여량(옵션 필요)", 13, MUTED, KR, "start")
d.t(C_X + 12, 514, "TLS 만료 · xDS 거부", 13, INK, KR, "start")

d.tone(C_X, 544, C_W, 104, WARN, r=6, op="10", sw=1.1)
d.t(C_X + 12, 570, "L7 부분 · 평균 한계", 13, WARN, KR, "start", 600)
d.t(C_X + 12, 594, "코드 · 큐 · 연결 오류", 13, INK, KR, "start")
d.t(C_X + 12, 616, "지연: 이동 평균 Gauge", 13, WARN, KR, "start")
d.t(C_X + 12, 638, "TLS 만료 없음 · xDS 없음", 13, MUTED, KR, "start")

# 8. 범례 (하단 여유 >= 20px)
d.legend(
    672,
    [
        ("핵심 초점", ACC),
        ("보완·로그", INFO),
        ("L7 전체", OK),
        ("L7 부분", WARN),
        ("사각지대", BAD),
    ],
)

out_path = _HERE.parent / "03-01.proxy-metrics-architecture.svg"
d.save(str(out_path))
print(f"generated: {out_path}")
