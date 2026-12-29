# 타입 스펙: type-architecture
# 5절 단일 수집 지점과 관측성 구조 — Prometheus /prometheus/ 스크랩, /metrics/ JSON 보조, 정적 VM·동적 K8s 외부 수집기 및 Controller 외부 생존 감시
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 508
d = D(W, H, "JENKINS · METRICS TOPOLOGY",
      "단일 수집 지점과 관측성 구조",
      "Prometheus 가 /prometheus/ 와 정적 VM·동적 K8s 외부 수집기를 스크랩하고 외부 생존 감시가 Controller 를 별도 확인하는 구조",
      lead="Jenkins 지표는 Controller /prometheus/ 단일 수집 · Agent OS 와 Controller 생존 감시는 외부 분리")


def draw_zone(x, y, w, h, label, c=MUTED, stroke=None):
    st = stroke or f"{INK}33"
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{st}" stroke-width="1" stroke-dasharray="4 4"/>')
    kr = any('가' <= ch <= '힣' for ch in label)
    size = 12
    tw = len(label) * (size * 1.0 if kr else size * 0.62) + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - 9}" width="{tw:.0f}" height="18" fill="{PAPER}"/>')
    d.t(x + 20, y + 4, label, size, c, KR if kr else MONO, "start", 600)


# ── 1. 구역 (Zones) ──────────────────────────────────────────────────────
draw_zone(16, 96, 888, 68, "OBSERVABILITY TIER")
draw_zone(16, 212, 416, 236, "CONTROLLER TIER", c=ACC, stroke=ACC)
draw_zone(448, 212, 456, 236, "AGENT OS TIER")


# ── 2. 외곽 그룹 카드 (화살표보다 먼저 그려 내부 끝점 화살촉 가림 방지) ───
# [Zone 2] Jenkins Controller 외곽 (Focal · 단일 원천)
d.tone(28, 228, 392, 208, c=ACC, r=6, op="12", sw=1.4)
d.t(40, 248, "Jenkins Controller", 13, ACC, KR, "start", 600)
d.t(40, 266, "애플리케이션 지표 단일 원천", 12, MUTED, KR, "start")

# [Zone 3] 정적 VM Agent 외곽 카드
d.box(460, 228, 188, 208, fill=PAPER2, stroke=OK, sw=1.1, r=6)
d.t(472, 248, "정적 VM Agent", 13, OK, KR, "start", 600)

# [Zone 3] 동적 K8s 환경 외곽 카드 (수집기는 Pod 밖 노드·클러스터 계층)
d.box(664, 228, 212, 208, fill=PAPER2, stroke=OK, sw=1.1, r=6)
d.t(676, 248, "동적 K8s 환경", 13, OK, KR, "start", 600)


# ── 3. 연결선 (Connectors) — 외곽 카드 위, 대상 박스 아래 ────────────────
# 4. 외부 생존 감시 -> Jenkins Controller (SPOF 대비 점선, CONTROLLER TIER 라벨 우측 통과)
d.arrow([(188, 154), (188, 228)], c=WARN, m="warn", sw=1.4, dash="4 3")
d.t(178, 188, "4 생존·OS 감시", 12, WARN, KR, "end", 600)

# 1. Prometheus -> Controller /prometheus/ (실선 스크랩)
d.arrow([(318, 154), (318, 236)], c=ACC, m="acc", sw=1.5)
d.t(328, 188, "1 스크랩", 12, ACC, KR, "start", 600)

# 2. Prometheus -> 정적 VM node_exporter (AGENT OS TIER 라벨 우측 통과)
d.arrow([(604, 154), (604, 264)], c=OK, m="ok", sw=1.4)
d.t(594, 188, "2 스크랩", 12, OK, KR, "end", 600)

# 3a. Prometheus -> 동적 K8s 워커 노드 kubelet/cAdvisor
d.arrow([(812, 154), (812, 264)], c=OK, m="ok", sw=1.4)
d.t(802, 188, "3a 노드", 12, OK, KR, "end", 600)

# 3b. Prometheus -> 클러스터 kube-state-metrics Service (우측 통로 경유)
d.arrow([(890, 154), (890, 343), (864, 343)], c=INFO, m="info", sw=1.4)
d.t(880, 188, "3b 상태", 12, INFO, KR, "end", 600)


# ── 4. 내부 대상 박스 (Components) ───────────────────────────────────────
# [Zone 1] 외부 생존 감시 + Prometheus 수집기
d.box(28, 112, 208, 42, fill=PAPER, stroke=WARN, sw=1.1, r=6)
d.t(132, 129, "외부 생존 감시", 13, WARN, KR, "middle", 600)
d.t(132, 146, "livenessProbe · OS 수집", 12, MUTED, KR, "middle")

d.box(256, 112, 636, 42, fill=PAPER, stroke=RULE, sw=1.0, r=6)
d.t(574, 129, "Prometheus 수집기", 13, INK, KR, "middle", 600)
d.t(574, 146, "시계열 저장 · 대시보드·경보 위임", 12, MUTED, KR, "middle")

# [Zone 2] 주 스크랩 엔드포인트: /prometheus/
d.box(228, 236, 180, 42, fill=PAPER, stroke=INFO, sw=1.2, r=4)
d.t(318, 253, "/prometheus/", 12, INFO, MONO, "middle", 600)
d.t(318, 270, "스크랩 · 120초 캐시", 12, MUTED, KR, "middle")

# [Zone 2] 보조 운영 진단 엔드포인트: /metrics/ (Prometheus 스크랩 미연결)
d.o.append(f'<rect x="40" y="286" width="368" height="30" rx="4" fill="{PAPER}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="3 3"/>')
d.t(52, 305, "/metrics/", 11, MUTED, MONO, "start", 600)
d.t(128, 305, "운영 진단 JSON · 권한/API 키", 12, MUTED, KR, "start")

# [Zone 2] 노출 지표 카드 (2열 고정 정렬)
d.box(40, 324, 368, 104, fill=PAPER, stroke=RULE, sw=0.8, r=4)
metrics_rows = [
    ("Queue", "jenkins.queue.size.value"),
    ("Executor", "jenkins.executor.in-use.value"),
    ("Build", "jenkins.job.building.duration"),
    ("JVM", "vm.memory.heap.usage · vm.gc.X.time"),
]
for idx, (grp, name) in enumerate(metrics_rows):
    ry = 344 + idx * 18
    d.t(52, ry, grp, 11, MUTED, MONO, "start", 600)
    d.t(120, ry, name, 11, INK, MONO, "start")
d.t(52, 418, "Dropwizard 이름 (/prometheus/ 는 _ 치환)", 12, MUTED, KR, "start")

# [Zone 3] 정적 VM 내부 박스
d.box(472, 264, 164, 46, fill=PAPER, stroke=OK, sw=1.0, r=4)
d.t(554, 283, "node_exporter", 12, OK, MONO, "middle", 600)
d.t(554, 301, "호스트 상주", 12, MUTED, KR, "middle")

d.box(472, 320, 164, 106, fill=PAPER, stroke=RULE, sw=0.8, r=4)
d.t(484, 342, "OS 자원", 12, MUTED, KR, "start", 600)
d.t(484, 368, "CPU · 메모리", 12, INK, KR, "start")
d.t(484, 392, "디스크 I/O", 12, INK, KR, "start")

# [Zone 3] 동적 K8s 내부 박스 (외부 수집기 2종 + 휘발 Pod 분리)
d.box(674, 264, 190, 46, fill=PAPER, stroke=OK, sw=1.0, r=4)
d.t(769, 282, "kubelet / cAdvisor", 11, OK, MONO, "middle", 600)
d.t(769, 300, "워커 노드 · 컨테이너", 12, MUTED, KR, "middle")

d.box(674, 320, 190, 46, fill=PAPER, stroke=INFO, sw=1.0, r=4)
d.t(769, 338, "kube-state-metrics", 11, INFO, MONO, "middle", 600)
d.t(769, 356, "클러스터 Service", 12, MUTED, KR, "middle")

d.o.append(f'<rect x="674" y="376" width="190" height="50" rx="4" fill="{PAPER}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(769, 396, "임시 빌드 Pod (휘발)", 12, MUTED, KR, "middle", 600)
d.t(769, 415, "수집기 미상주 · 삭제", 12, MUTED, KR, "middle")


# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(464, [
    ("Controller 단일 원천", ACC),
    ("Agent OS·노드 수집", OK),
    ("API·스크랩 경로", INFO),
    ("외부 생존 감시", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "07-03.metrics-topology.svg")
d.save(out_path)
print("ok 07-03.metrics-topology.svg")
