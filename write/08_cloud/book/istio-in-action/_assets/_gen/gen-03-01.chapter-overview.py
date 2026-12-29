# 03-01 학습 목표 뒤 줄기 그림(개념도) — 요청 한 건이 Envoy 를 지나는 길(가운데)과 그 길을 정하는 설정 두 갈래(istiod xDS·ADS vs 정적 파일) 및 앱 잔여 책임·관측을 한 장에 잇는다.
# 값 근거: 03-01 본문 §1~§7 — downstream → Listener(:15001) → Route → Cluster → upstream(§2),
#          정적 YAML · xDS(LDS/RDS/CDS/EDS/ADS) · 파드 내 istio-agent 로컬 SDS(§5), Admin API(:15000)(§6), istiod·Prometheus 스크랩(pull)·Jaeger 스팬(push)(§7).
# 공식 근거: Envoy v3 xDS/ADS, Istio 1.5+ istiod, Istio Security Concepts(로컬 SDS), Istio Prometheus scrape(pull) · Distributed Tracing(§3·§7 각주).
# 타입 스펙: type-architecture — 구성요소를 존으로 묶고 직각 화살표(d.arrow)로 잇는 노드 그래프.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 984, 700


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


d = D(W, H, "ARCHITECTURE · 03-01 OVERVIEW",
      "Envoy가 요청을 넘기고 Istio가 그 Envoy에 설정을 댄다",
      "3장의 줄기 그림. 가운데 데이터 플레인의 앱 프로세스 밖 L7 프록시(Envoy)에서 요청이 downstream → Listener → Route → Cluster → upstream 으로 흐른다. "
      "위쪽에서는 Istio의 istiod가 Kubernetes API를 읽어 단일 xDS·ADS 스트림(LDS·RDS·CDS·EDS)으로 설정·디스커버리를 내려보내고, CA 서명 워크로드 인증서는 파드 내 istio-agent가 로컬 SDS로 넘긴다. 소규모 환경은 정적 설정 파일을 쓴다. "
      "아래쪽에는 앱 잔여 책임(§3), Admin API(:15000, §6), 관측 백엔드(Prometheus 스크랩 pull · Jaeger 스팬 push, §7)가 이어진다.",
      lead="화살표는 흐름 방향, 칩은 해당 절입니다. 가운데가 요청 경로, 위쪽이 설정 공급, 아래쪽이 앱 책임과 관측입니다.")


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(245,245,245,0.025)" stroke="rgba(245,245,245,0.22)" stroke-width="1.0"/>')
    lw = int(sum(13 if "가" <= ch <= "힣" else 7.5 for ch in label)) + 24
    d.o.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="22" rx="3" fill="{PAPER}"/>')
    d.t(x + 12 + lw / 2, y + 19, label, 13, INK, KR, "middle", 600)


def node(x, y, w, h, title, sub, c, sec, focal=False, sub2=None):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1e", 1.4)
    else:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
    d.chip(x + 26, y + 16, sec, ACC if focal else c, 11)
    d.t(x + w / 2, y + 40, title, 14, ACC if focal else c, kr(title), "middle", 600)
    d.t(x + w / 2, y + 60, sub, 13, MUTED, kr(sub), "middle")
    if sub2:
        d.t(x + w / 2, y + 78, sub2, 13, MUTED, kr(sub2), "middle")


# 존 (배경 → 존 → 화살표 → 노드)
zone(24, 100, 936, 168, "설정 공급과 운영 지원 (컨트롤 플레인 · 정적 파일)")
zone(192, 328, 596, 172, "앱 프로세스 밖 L7 프록시(Envoy) · 요청의 길")

# 위 존 노드 좌표 (xDS·ADS는 별도 서버 박스로 두지 않고 istiod 스트림 화살표로 표현)
K8 = (44, 140, 224, 96)      # Kubernetes API
IS = (336, 136, 320, 108)    # istiod (focal)
ST = (736, 140, 204, 96)     # 정적 설정 파일

# 가운데 요청 경로 노드 좌표 (K8·RT·CL 폭 여유 확보)
DN = (24, 384, 128, 80)      # downstream
LS = (208, 384, 140, 80)     # Listener
RT = (380, 384, 180, 80)     # Route
CL = (592, 384, 180, 80)     # Cluster
UP = (832, 384, 128, 80)     # upstream

# 아래 노드 좌표 (앱 잔여 책임 WARN 색 분리 · 관측 백엔드 pull/push 분리)
AP = (24, 560, 236, 72)      # 앱 잔여 책임
AD = (284, 560, 224, 72)     # Admin API (:15000)
TL = (536, 560, 304, 72)     # 관측 백엔드 (Prometheus · Jaeger)


def cx(r): return r[0] + r[2] / 2
def cy(r): return r[1] + r[3] / 2


# 화살표 (노드보다 먼저 — 전부 d.arrow 직각 좌표)
# 1) 위 존 가로 흐름: K8 -> istiod
d.arrow([(K8[0] + K8[2], cy(K8)), (IS[0] - 2, cy(K8))], ACC, "acc", 1.4)
d.t((K8[0] + K8[2] + IS[0]) / 2, cy(K8) - 10, "의도", 13, MUTED, KR)

# 2) 설정 내려감: istiod -> Envoy 존(ADS 단일 gRPC 스트림 + 파드 내 istio-agent 로컬 SDS 분리), 정적 파일 -> Envoy 존
d.arrow([(440, IS[1] + IS[3]), (440, 326)], OK, "ok", 1.5)
d.t(428, 288, "xDS·ADS (§5)", 13, OK, KR, "end", 600)
d.t(428, 308, "LDS·RDS·CDS·EDS", 12, MUTED, MONO, "end")

d.arrow([(532, IS[1] + IS[3]), (532, 326)], OK, "ok", 1.3, dash="4 3")
d.t(544, 288, "CA 서명 → istio-agent", 12, OK, KR, "start", 600)
d.t(544, 308, "로컬 SDS(인증서)", 12, MUTED, KR, "start")

d.arrow([(cx(ST), ST[1] + ST[3]), (cx(ST), 296), (724, 296), (724, 326)], MUTED, "ar", 1.2)
d.t(782, 286, "소규모 정적 파일", 12, MUTED, KR, "middle")

# 3) 가운데 요청 경로: downstream -> Listener -> Route -> Cluster -> upstream
for a, b in ((DN, LS), (LS, RT), (RT, CL), (CL, UP)):
    d.arrow([(a[0] + a[2], cy(a)), (b[0] - 2, cy(a))], INFO, "info", 1.5)
d.t((DN[0] + DN[2] + LS[0]) / 2, cy(DN) - 10, "호출", 13, INFO, KR)
d.t((CL[0] + CL[2] + UP[0]) / 2, cy(CL) - 10, "전달", 13, INFO, KR)

# 4) 아래 연결
# downstream -> 앱 잔여 책임 (WARN 색 분리)
d.arrow([(cx(DN), DN[1] + DN[3]), (cx(DN), AP[1] - 2)], WARN, "warn", 1.3)
d.t(cx(DN) + 12, 532, "앱 직접 처리", 13, WARN, KR, "start")

# Envoy 존 -> Admin API
d.arrow([(cx(AD), 500), (cx(AD), AD[1] - 2)], OK, "ok", 1.3)
d.t(cx(AD) + 12, 532, "카운터 노출", 13, OK, KR, "start")

# 관측 백엔드: Prometheus 스크랩(pull, 상향) + Jaeger 스팬(push, 하향) 분리
px_pull = 604
px_push = 716
d.arrow([(px_pull, TL[1]), (px_pull, 502)], OK, "ok", 1.3)
d.t(px_pull - 10, 532, "스크랩(pull)", 12, OK, KR, "end", 600)
d.arrow([(px_push, 500), (px_push, TL[1] - 2)], MUTED, "ar", 1.3)
d.t(px_push + 10, 532, "스팬(push)", 12, MUTED, KR, "start")

# 노드 배치
node(*K8, "Kubernetes API", "VirtualService · 레지스트리", MUTED, "§7")
node(*IS, "istiod", "설정(ADS) · 디스커버리 · CA 서명", ACC, "§7", focal=True, sub2="텔레메트리 연동 설정")
node(*ST, "정적 설정 파일", "JSON / YAML", MUTED, "§5·6")

node(*DN, "downstream", "호출 앱 · curl", INFO, "§1·2")
node(*LS, "Listener", "입구 · 포트", INFO, "§2")
node(*RT, "Route", "규칙 · 타임아웃 · 재시도", INFO, "§2·3")
node(*CL, "Cluster", "디스커버리·LB·이상치", INFO, "§2·3")
node(*UP, "upstream", "대상 서비스", INFO, "§2")

node(*AP, "앱 잔여 책임", "재시도 정책 · 추적 헤더 전파", WARN, "§3")
node(*AD, "Admin API (:15000)", "/stats, /config_dump", OK, "§6")
node(*TL, "관측 백엔드", "Prometheus(pull) / Jaeger(push)", MUTED, "§7")

d.chip(756, 344, "§4", MUTED, 11)
d.legend(H - 44, [
    ("요청 경로", INFO),
    ("설정·관측", OK),
    ("앱 잔여 책임", WARN),
    ("Istio 중심", ACC),
    ("외부·정적", MUTED),
])
d.save("03-01.chapter-overview.svg")
print("ok 03-01 chapter-overview")
