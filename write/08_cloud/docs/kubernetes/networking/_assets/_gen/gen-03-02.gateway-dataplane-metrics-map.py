#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""Gateway API 컨트롤플레인 상태 평면과 5대 데이터플레인 메트릭·실패 신호 지도."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 664
assert W % 4 == 0 and H % 4 == 0


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, f"overflow: {txt!r} w={w:.1f} > {limit}"


def zone(d, x, y, w, h, label):
    """D.zone 규약 준수: 존 상단 안쪽(+20px) 배치로 테두리 겹침 제거."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}" fill-opacity="0.02" stroke="{INK}" stroke-opacity="0.16" '
        f'stroke-width="0.9" stroke-dasharray="4,3"/>'
    )
    d.t(x + 16, y + 20, label, 13, MUTED, KR, "start", 600)


def step_badge(d, cx, cy, label, col):
    """순서 번호 원형 배지: PAPER 바탕 위 테두리 원 + 중앙 숫자."""
    r = 10
    d.o.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>'
    )
    d.t(cx, cy + 4, label, 11, col, MONO, "middle", 600)


def card(d, x, y, w, h, title, line2, line3, col, l3_col=MUTED, focal=False):
    if focal:
        d.tone(x, y, w, h, col, r=6, op="1E", sw=1.4)
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.1)
    t_fam = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    t_sz = 13
    fit(title, t_sz, w - 16)
    fit(line2, 12, w - 16)
    l3_fam = KR if any("가" <= ch <= "힣" for ch in line3) else MONO
    l3_sz = 13 if l3_fam == KR else 12
    fit(line3, l3_sz, w - 16)
    d.t(x + w / 2, y + 22, title, t_sz, col, t_fam, "middle", 600)
    d.t(x + w / 2, y + 41, line2, 12, INK, MONO, "middle")
    d.t(x + w / 2, y + 59, line3, l3_sz, l3_col, l3_fam, "middle")


d = D(
    W,
    H,
    "KUBERNETES · GATEWAY API OBSERVABILITY",
    "Gateway API 관측 평면과 데이터플레인 메트릭",
    "HTTPRoute 배포와 수집 주기에서 컨트롤플레인 리소스 상태(Accepted·ResolvedRefs·Programmed)와 컨트롤러 메트릭(istiod :15014, cilium-operator :9963, NGF CP :9113), cert-manager(:9402), 파드형 4대 데이터플레인(Envoy Gateway :19001, Istio :15020/:15090, NGF DP :9113 OSS 4지표 Agent 한계, Traefik :8082), 노드 공유 DaemonSet(cilium-envoy :9964, cilium-agent :9962, Hubble :9965)이 Prometheus 수집기로 모이는 경로와 실패 신호를 보여 준다.",
    "시작: HTTPRoute 배포·수집 주기 — 컨트롤플레인 상태와 5대 데이터플레인 메트릭·실패 신호 분리",
)

# 1. 존 구획 (3개 flat dashed zones, 상단 36px 확보로 라벨 여백 >=16px)
# Zone 1: y=96..212 (h=116), cards y=132..200 (h=68)
zone(d, 24, 96, 892, 116, "컨트롤플레인")
# Zone 2: y=260..452 (h=192), central corridor x=600..644 (44px)
zone(d, 24, 260, 576, 192, "파드형 L7")
# Zone 3: y=260..452 (h=192)
zone(d, 644, 260, 272, 192, "노드 DS")

# 2. 직각 화살표 (노드 뒤 z-order; 실선=주 설정·L7 수집, 점선=컨트롤러·발급기 보조 수집)
# 1: GW·HTTPRoute 상태(focal) -> Zone 2(파드형) & Zone 3(노드 공유 DS)
d.arrow([(160, 200), (160, 258)], ACC, "acc", sw=1.4)
d.path(
    "M 160,236 H 852 Q 860,236 860,244 V 258",
    ACC,
    sw=1.4,
    m="acc",
)
# 2: Zone 2 하단 -> Prometheus 수집기 상단
d.arrow([(312, 452), (312, 494)], OK, "ok", sw=1.4)
# 3: Zone 3 하단 -> Prometheus 수집기 상단
d.arrow([(780, 452), (780, 494)], OK, "ok", sw=1.4)
# 4: 컨트롤러 메트릭 하단(x=560) -> 중앙 통로(x=622) -> Prometheus 수집기 상단 (점선)
d.path(
    "M 560,200 V 216 Q 560,224 568,224 H 614 Q 622,224 622,232 V 494",
    INFO,
    sw=1.2,
    m="info",
    dash="4,3",
)
# 5: cert-manager :9402 우측 -> 외곽 통로(x=936) -> Prometheus 수집기 우측면 (점선)
d.path(
    "M 904,166 H 928 Q 936,166 936,174 V 510 Q 936,518 928,518 H 918",
    INFO,
    sw=1.2,
    m="info",
    dash="4,3",
)

# 3. Zone 1 노드 (y=132..200, h=68)
card(
    d, 36, 132, 248, 68,
    "GW·HTTPRoute 상태",
    "Accepted·ResolvedRefs",
    "GW: Programmed",
    ACC, l3_col=MUTED, focal=True,
)
card(
    d, 300, 132, 276, 68,
    "컨트롤러 메트릭",
    "istiod :15014 · operator :9963",
    "NGF CP :9113",
    INFO,
)
card(
    d, 592, 132, 312, 68,
    "cert-manager",
    ":9402/metrics",
    "certmanager_certificate_ready_status",
    INFO,
)

# 4. Zone 2 노드 (파드형 2x2, NGF DP 는 OK 테두리 + 중립 한계 라벨로 색 충돌 제거)
card(
    d, 40, 296, 262, 68,
    "Envoy GW · PodMonitor",
    ":19001/stats/prometheus",
    "준비 :19003",
    OK,
)
card(
    d, 322, 296, 262, 68,
    "Istio Gateway",
    ":15020 / :15090",
    "istio_requests_total",
    OK,
)
card(
    d, 40, 376, 262, 68,
    "NGF DP · ServiceMonitor",
    ":9113/metrics",
    "OSS 4지표 (Agent 한계)",
    OK, l3_col=MUTED,
)
card(
    d, 322, 376, 262, 68,
    "Traefik · metrics",
    ":8082/metrics",
    "reloads · tls_not_after",
    OK,
)

# 5. Zone 3 노드 (노드 공유 DaemonSet)
card(
    d, 660, 296, 240, 68,
    "cilium-envoy (DS)",
    ":9964 (envoy_*)",
    "공유 폭발 반경",
    OK,
)
card(
    d, 660, 376, 240, 68,
    "cilium-agent · Hubble",
    ":9962 / :9965",
    "eBPF·플로우",
    INFO,
)

# 6. 수집기 수신 바 (2·3·4·5 화살표가 모두 이 상자에 착지; 중앙 x=470 정렬)
d.box(24, 496, 892, 44, PAPER2, RULE, 1.0, r=8)
d.t(458, 523, "Prometheus", 13, INK, KR, "end", 600)
d.t(472, 523, "scrape·Alertmanager", 12, MUTED, MONO, "start")

# 7. 수집기 하단 평가 신호 3카드 (실패 경고는 WARN 전용, 외부 프로브는 INFO)
SIGS = [
    (24, 248, "설정 거부", "update_rejected", WARN),
    (288, 356, "TLS 만료", "envoy_server_days_until_first_cert_expiring", WARN),
    (660, 256, "외부 검증", "Blackbox probe_ssl", INFO),
]
for sx, sw, st1, st2, sc in SIGS:
    cx = sx + sw / 2
    d.line(cx, 540, cx, 556, RULE, 1.0)
    d.tone(sx, 556, sw, 48, sc, r=6, op="12", sw=1.0)
    fit(st1, 13, sw - 16)
    fit(st2, 12, sw - 16)
    d.t(cx, 575, st1, 13, sc, KR, "middle", 600)
    d.t(cx, 594, st2, 12, INK, MONO, "middle")

# 8. 순서 번호 원형 배지 (통로 중앙 배치)
step_badge(d, 160, 236, "1", ACC)
step_badge(d, 312, 474, "2", OK)
step_badge(d, 780, 474, "3", OK)
step_badge(d, 622, 356, "4", INFO)
step_badge(d, 936, 356, "5", INFO)

# 9. 범례 (단일 행: 색 스와치 + 실선/점선 선 스타일; 하단 여백 664 - 640 = 24px >= 16px)
ly = 620
d.line(12, ly, W - 24, ly, RULE, 0.8)
d.t(12, ly + 20, "LEGEND", 8, SOFT, MONO, "start")
lx = 76
for lab, c in [
    ("수락 (focal)", ACC),
    ("L7 데이터플레인", OK),
    ("실패 신호", WARN),
    ("컨트롤러·보조", INFO),
]:
    d.o.append(
        f'<rect x="{lx}" y="{ly + 9}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 20, ly + 20, lab, 13, MUTED, KR, "start")
    lx += 34 + int(text_w(lab, 13))

lx += 10
d.line(lx, ly + 15, lx + 24, ly + 15, MUTED, 1.4)
d.t(lx + 30, ly + 20, "실선: 설정·L7", 13, MUTED, KR, "start")
lx += 46 + int(text_w("실선: 설정·L7", 13))
d.o.append(
    f'<line x1="{lx}" y1="{ly + 15}" x2="{lx + 24}" y2="{ly + 15}" '
    f'stroke="{INFO}" stroke-width="1.2" stroke-dasharray="4,3"/>'
)
d.t(lx + 30, ly + 20, "점선: 보조 수집", 13, MUTED, KR, "start")
lx += 46 + int(text_w("점선: 보조 수집", 13))
assert lx <= W - 12, f"legend overflow: {lx} > {W - 12}"
lx2 = lx

out = ASSETS / "03-02.gateway-dataplane-metrics-map.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H} legend_end=({lx},{lx2})")
