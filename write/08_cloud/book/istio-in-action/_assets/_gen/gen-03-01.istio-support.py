# 03-01 §7 Istio가 Envoy를 지원하는 네 축 — 설정 · 디스커버리 · 인증서 · 텔레메트리 연동.
# 값 근거: 03-01 본문 §7(Kubernetes API, istiod 4역할, xDS 설정 전달 + CA 서명→istio-agent 로컬 SDS, Prometheus pull :15020/stats/prometheus 기본 병합, Jaeger/Zipkin push).
# 타입 스펙: type-architecture — 구성요소와 연결. 존 셋(컨트롤 플레인 · 데이터 플레인 · 관측 인프라), 초점 1곳(istiod), 직각 연결선.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 624
d = D(W, H, "ISTIO IN ACTION · 03-01 §7",
      "Istio가 Envoy를 지원하는 네 가지 역할",
      "Kubernetes API에서 Istio 설정과 서비스 레지스트리를 읽은 istiod가 설정·디스커버리·CA 인증서 서명·텔레메트리 연동 네 역할을 맡는다. "
      "xDS·텔레메트리 설정은 Envoy에 전달되고, 워크로드 인증서는 istiod CA가 서명해 파드 내 istio-agent 로컬 SDS로 Envoy에 넘긴다. "
      "메트릭은 Prometheus가 기본 병합 포트 :15020/stats/prometheus를 스크랩(pull)하고, 분산 추적 스팬은 데이터 플레인이 Jaeger·Zipkin으로 전송(push)한다.",
      "istiod가 네 역할을 맡고, Prometheus는 :15020/stats/prometheus 스크랩(pull)·Jaeger/Zipkin은 스팬(push)으로 수집합니다")


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(245,245,245,0.025)" stroke="rgba(245,245,245,0.20)" stroke-width="0.9"/>')
    lw = len(label) * 13 + 22
    d.o.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="20" rx="2" fill="{PAPER}"/>')
    d.t(x + 12 + lw / 2, y + 18, label, 13, INK, KR, "middle", 600)


def node(x, y, w, h, title, subs, focal=False, align="middle"):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, ACC if focal else INK, KR, "middle", 600)
    for i, s in enumerate(subs):
        if align == "start":
            d.t(x + 16, y + 52 + i * 22, s, 12, MUTED, KR, "start")
        else:
            d.t(x + w / 2, y + 50 + i * 20, s, 12, MUTED, KR)


# 존 (배경 → 존 → 화살표 → 노드)
zone(252, 124, 212, 208, "컨트롤 플레인")
zone(640, 104, 256, 264, "데이터 플레인")
zone(520, 440, 376, 116, "관측 인프라")

# 좌표
K8 = (16, 184, 132, 92)        # Kubernetes API
IS = (264, 160, 188, 152)      # istiod (4역할)
EA = (660, 136, 216, 84)       # Envoy A
EB = (660, 264, 216, 84)       # Envoy B
PR = (544, 472, 172, 68)       # Prometheus
JG = (732, 472, 152, 68)       # Jaeger / Zipkin


def cx(n): return n[0] + n[2] / 2
def cy(n): return n[1] + n[3] / 2


# 화살표 — 노드보다 먼저
# 1) Kubernetes API -> istiod (가로, x=148 ~ 264)
d.path(f"M {K8[0] + K8[2]} {cy(K8)} H {IS[0] - 2}", MUTED, 1.2, m="ar")
d.t(206, cy(K8) - 10, "설정 읽기", 12, MUTED, KR)
d.t(206, cy(K8) + 22, "레지스트리 읽기", 12, MUTED, KR)

# 2) istiod -> 데이터 플레인 사이드카(Envoy + istio-agent) (수평선 x=452..628 위에 라벨 배치)
x1, y1 = IS[0] + IS[2], cy(IS)
split_x = 628
ya, yb = cy(EA), cy(EB)
d.path(f"M {x1} {y1} H {split_x - 8} Q {split_x} {y1} {split_x} {y1 - 8} V {ya + 8} Q {split_x} {ya} {split_x + 8} {ya} H {EA[0] - 2}", MUTED, 1.2, m="ar")
d.path(f"M {x1} {y1} H {split_x - 8} Q {split_x} {y1} {split_x} {y1 + 8} V {yb - 8} Q {split_x} {yb} {split_x + 8} {yb} H {EB[0] - 2}", MUTED, 1.2, m="ar")
# 컨트롤 플레인 우측(464)과 수직 분기선(628) 사이 중앙(x=546)
d.t(546, y1 - 12, "xDS · 텔레메트리", 12, MUTED, KR, "middle", 600)
d.t(546, y1 + 20, "CA 서명 → istio-agent", 12, MUTED, KR, "middle")
d.t(546, y1 + 38, "로컬 SDS(인증서)", 12, MUTED, KR, "middle")

# 3) 관측 인프라 ↔ 데이터 플레인 (Prometheus 상향 pull, Jaeger/Zipkin 하향 push)
pr_x = 676
jg_x = cx(JG)  # 808
# Prometheus -> 데이터 플레인 (상향 pull)
d.path(f"M {pr_x} {PR[1]} V 370", OK, 1.4, m="ok")
d.t(pr_x - 12, 392, "스크랩(pull)", 12, OK, KR, "end", 600)
d.t(pr_x - 12, 410, ":15020/stats/prometheus", 11, MUTED, MONO, "end")
d.t(pr_x - 12, 428, "(기본 병합)", 12, MUTED, KR, "end")

# 데이터 플레인 -> Jaeger/Zipkin (하향 push)
d.path(f"M {jg_x} 368 V {JG[1] - 2}", INFO, 1.4, m="info")
d.t(jg_x - 12, 408, "스팬(push)", 12, INFO, KR, "end", 600)

# 노드
node(*K8, "Kubernetes API", ["VirtualService", "서비스 레지스트리"])
node(*IS, "istiod", [
    "1. 설정 (xDS 구현)",
    "2. 레지스트리 추상화",
    "3. CA 서명·인증서 순환",
    "4. 텔레메트리 설정",
], focal=True, align="start")
node(*EA, "Envoy 사이드카", ["서비스 A", "istio-agent 로컬 SDS"])
node(*EB, "Envoy 사이드카", ["서비스 B", "istio-agent 로컬 SDS"])
node(*PR, "Prometheus", ["시계열 메트릭"])
node(*JG, "Jaeger / Zipkin", ["분산 추적 스팬"])

d.legend(580, [
    ("istiod 네 가지 역할", ACC),
    ("메트릭 스크랩(pull)", OK),
    ("스팬 전송(push)", INFO),
])
d.save("03-01.istio-support.svg")
print("ok 03-01 istio-support")
