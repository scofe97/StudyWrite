# 타입 스펙: type-architecture
# 13-01 서버 측 디스커버리와 내부 ClusterIP 패킷 전달 구조
# 원서 근거: Ch13 Fig 13-1~13-3(p.2-5), Ex 13-1 random-generator(p.4), Virtual IP & Readiness(p.7).
# 경계 정정: CoreDNS(kube-system 애드온)를 컨트롤 플레인 존에서 분리하고 API Server watch 경유를 명시하며 Pod C 화살표 제거.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 592

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "서버 측 디스커버리와 내부 ClusterIP 패킷 전달",
      "API Server의 Service·EndpointSlice 변경을 CoreDNS(kube-system 애드온)와 kube-proxy(또는 eBPF)가 "
      "상시 watch로 동기화하고, 클라이언트 Pod가 CoreDNS에서 고정 ClusterIP(10.109.72.32)를 조회해 "
      "정상 Pod A·B(:8080)로만 각각 3a·3b DNAT 전달되며 NotReady Pod C는 EndpointSlice에서 제외되는 아키텍처",
      lead="소비자 Pod는 고정 DNS 이름만 부르고, watch 동기화·선별·DNAT 전달은 플랫폼이 맡습니다")

def zone(x, y, w, h, label, stroke=RULE, dash="6 4", lx=None):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{stroke}" stroke-width="1.0" stroke-dasharray="{dash}"/>')
    d.t(lx if lx is not None else x + 16, y + 24, label, 13, MUTED, KR, "start", 600)

def is_ascii(s): return all(ord(c) < 128 or c in '·:/-→()' for c in s)

def card(x, y, w, h, title, sub, tag=None, c=None, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
        tc, sc = ACC, INK
    elif c:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        tc, sc = c, MUTED
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
        tc, sc = INK, MUTED
    cx = x + w // 2
    t_fam = MONO if is_ascii(title) else KR
    if tag:
        d.t(cx, y + 24, title, 14, tc, t_fam, "middle", 600)
        d.t(cx, y + 46, sub, 11 if is_ascii(sub) else 13, sc,
            MONO if is_ascii(sub) else KR, "middle")
        d.t(cx, y + 66, tag, 11 if is_ascii(tag) else 13, MUTED,
            MONO if is_ascii(tag) else KR, "middle")
    else:
        d.t(cx, y + 24, title, 14, tc, t_fam, "middle", 600)
        d.t(cx, y + 47, sub, 11 if is_ascii(sub) else 13, sc,
            MONO if is_ascii(sub) else KR, "middle")

# ── Z-Order 1: 영역 3개 (flat zones <= 3, CoreDNS는 컨트롤 플레인 밖 애드온) ──
# Zone 1: 컨트롤 플레인 (상단 우측)
Z1_X, Z1_Y, Z1_W, Z1_H = 380, 96, 556, 116
zone(Z1_X, Z1_Y, Z1_W, Z1_H, "컨트롤 플레인 (API · 컨트롤러)", INFO)

# Zone 2: 송신 노드 (하단 좌측) — 라벨을 x=204 로 배치해 1a/1b/0b 와 교차 0
Z2_X, Z2_Y, Z2_W, Z2_H = 24, 268, 488, 244
zone(Z2_X, Z2_Y, Z2_W, Z2_H, "송신 노드 (디스커버리 에이전트 없음)", ACC, lx=196)

# Zone 3: 백엔드 Pod 집합 (하단 우측)
Z3_X, Z3_Y, Z3_W, Z3_H = 596, 268, 340, 244
zone(Z3_X, Z3_Y, Z3_W, Z3_H, "백엔드 Pod (app: random-generator)", OK)

# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
DNS_X, DNS_Y, DNS_W, DNS_H = 24, 120, 260, 76
API_X, API_Y, API_W, API_H = 396, 132, 220, 64
EPS_X, EPS_Y, EPS_W, EPS_H = 676, 132, 244, 64

CLI_X, CLI_Y, CLI_W, CLI_H = 44, 308, 196, 80
KP_X,  KP_Y,  KP_W,  KP_H  = 312, 308, 184, 80
VIP_X, VIP_Y, VIP_W, VIP_H = 44, 424, 452, 64

PA_X, PA_Y, PA_W, PA_H = 612, 308, 308, 52
PB_X, PB_Y, PB_W, PB_H = 612, 376, 308, 52
PC_X, PC_Y, PC_W, PC_H = 612, 444, 308, 52

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 교차 0, 대각선 0) ──────────────────
# EndpointSlice 컨트롤러 -> API Server (Ready 명단 기록)
d.arrow([(EPS_X - 4, 164), (API_X + API_W + 4, 164)], INFO, "info", 1.4)
d.t((API_X + API_W + EPS_X) // 2, 152, "기록", 12, INFO, KR, "middle", 600)

# 0a. API Server -> CoreDNS (상시 watch · Service 변경 반영)
d.arrow([(API_X - 4, 164), (DNS_X + DNS_W + 4, 164)], INFO, "info", 1.4, dash="5 4")
d.t(332, 152, "0a watch", 12, INFO, MONO, "middle", 600)

# 0b. API Server -> kube-proxy · eBPF (상시 watch · Ready EndpointSlice 동기화)
X0B = 460
d.arrow([(X0B, API_Y + API_H + 4), (X0B, KP_Y - 4)], INFO, "info", 1.4, dash="5 4")
d.t(X0B + 12, 244, "0b watch", 12, INFO, MONO, "start", 600)

# 1a. 클라이언트 Pod -> CoreDNS (DNS 조회, 수직 상향)
X1_UP = CLI_X + 64        # 108
d.arrow([(X1_UP, CLI_Y - 4), (X1_UP, DNS_Y + DNS_H + 4)], INFO, "info", 1.5)
d.t(X1_UP - 8, 244, "1a 조회", 13, INFO, KR, "end", 600)

# 1b. CoreDNS -> 클라이언트 Pod (VIP 반환, 수직 하향 점선)
X1_DN = CLI_X + 124       # 168
d.arrow([(X1_DN, DNS_Y + DNS_H + 4), (X1_DN, CLI_Y - 4)], INFO, "info", 1.4, dash="5 4")
d.t(X1_DN + 8, 244, "1b VIP 반환", 13, INFO, KR, "start", 600)

# 2. 클라이언트 Pod -> kube-proxy · eBPF (VIP:80 전송, 수평)
MID_Y = CLI_Y + CLI_H // 2   # 348
d.arrow([(CLI_X + CLI_W + 4, MID_Y), (KP_X - 4, MID_Y)], ACC, "acc", 1.6)
d.t((CLI_X + CLI_W + KP_X) // 2, MID_Y - 12, "2 VIP", 13, ACC, KR, "middle", 600)

# 커널 규칙 카드 연결선 (부유 방지 보조선)
d.line(408, KP_Y + KP_H, 408, VIP_Y, RULE, 1.0, "4 4")

# 3a·3b. kube-proxy(또는 eBPF) -> Pod A · Pod B (DNAT :8080 전달)
BUS_X = 528
LBL_X = 562
Y_PA = PA_Y + PA_H // 2      # 334
d.path(f"M {KP_X + KP_W + 4} {Y_PA} H {PA_X - 4}", OK, 1.6, m="ok")
d.t(LBL_X, Y_PA - 12, "3a DNAT", 12, OK, KR, "middle", 600)

Y_PB = PB_Y + PB_H // 2      # 402
d.path(f"M {KP_X + KP_W + 4} 364 H {BUS_X - 8} Q {BUS_X} 364 {BUS_X} 372 "
       f"V {Y_PB - 8} Q {BUS_X} {Y_PB} {BUS_X + 8} {Y_PB} H {PB_X - 4}",
       OK, 1.5, m="ok")
d.t(LBL_X, Y_PB + 20, "3b DNAT", 12, OK, KR, "middle", 600)

# Pod C (NotReady): EndpointSlice 미포함이므로 화살표 없음

# ── Z-Order 3: 노드 카드 ────────────────────────────────────────────────────
card(DNS_X, DNS_Y, DNS_W, DNS_H, "CoreDNS", "kube-system 애드온 · DNS", "random-generator → 10.109.72.32", c=INFO)
card(API_X, API_Y, API_W, API_H, "API Server", "Service · EndpointSlice 정본", c=INFO)
card(EPS_X, EPS_Y, EPS_W, EPS_H, "EndpointSlice 컨트롤러", "Ready Pod만 명단 기록", c=INFO)

card(CLI_X, CLI_Y, CLI_W, CLI_H, "클라이언트 Pod", "시작: random-generator", "디스커버리 에이전트 없음", c=INFO)
card(KP_X, KP_Y, KP_W, KP_H, "kube-proxy (또는 eBPF)", "VIP 10.109.72.32:80", "DNAT · 출발지 IP 보존", focal=True)
card(VIP_X, VIP_Y, VIP_W, VIP_H, "가상 IP 규칙 (TCP :80 → :8080)", "노드 커널 규칙 · iptables·nftables: ICMP 미등록")

card(PA_X, PA_Y, PA_W, PA_H, "Pod A (Ready)", "10.244.1.12:8080 · 트래픽 수신", c=OK)
card(PB_X, PB_Y, PB_W, PB_H, "Pod B (Ready)", "10.244.2.15:8080 · 트래픽 수신", c=OK)
card(PC_X, PC_Y, PC_W, PC_H, "Pod C (NotReady)", "미포함 · EndpointSlice 제외", c=BAD)

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = Z2_Y + Z2_H + 24     # 536
d.legend(LEG_Y, [
    ("제어 · DNS watch", INFO),
    ("송신 DNAT", ACC),
    ("Ready 전달", OK),
    ("NotReady 제외", BAD),
])

d.save("13-01.internal-discovery.svg")
print("ok gen-13-01.internal-discovery")
