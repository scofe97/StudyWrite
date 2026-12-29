# 타입 스펙: type-data-flow
# 24-01 L3/L4 NetworkPolicy + L7 Envoy AuthorizationPolicy 2단 강제 흐름
# 원서 근거: Ch24 Network Policies(p.3-4) + Authorization Policies(p.13-16, Ex 24-6/24-7).
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

# ── §2 Layout formulas (4 레인 × 4 단계, 모두 4의 배수) ─────────────────────
LABEL_COL_W = 164
STEP_SLOT_W = 200
RIGHT_PAD = 12

LANES = [
    ("발신 Pod", "prometheus NS"),
    ("목적지 노드 커널", "CNI · L3/L4 정책"),
    ("목적지 Pod", "Envoy + 앱 컨테이너"),
    ("차단 · 거부", "드롭 · 403 반환"),
]

STEPS = [
    ("01", "요청 발신", False),
    ("02", "L3/L4 강제", False),
    ("03", "L7 인가", True),
    ("04", "최종 처리", False),
]

N_LANES, N_STEPS = len(LANES), len(STEPS)
W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD   # 164 + 800 + 12 = 976
HEADER_Y = 92
HEADER_H = 56
LANE_H = 88
LEGEND_TOP = HEADER_Y + HEADER_H + N_LANES * LANE_H   # 148 + 352 = 500
H = LEGEND_TOP + 52                                    # 552

NODE_W, NODE_H = 148, 68

def lane_top(k): return HEADER_Y + HEADER_H + k * LANE_H
def lane_mid(k): return lane_top(k) + LANE_H // 2
def step_cx(j): return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2
def node_x(j): return step_cx(j) - NODE_W // 2
def node_y(k): return lane_top(k) + (LANE_H - NODE_H) // 2

d = D(W, H, "KUBERNETES PATTERNS · 24-01",
      "L3/L4 CNI 필터에서 L7 Envoy 인가까지의 2단 강제 흐름",
      "prometheus 네임스페이스 발신 Pod의 요청이 목적지 노드 커널의 CNI(iptables·eBPF) L3/L4 필터를 거쳐 "
      "목적지 Pod 안의 Envoy 사이드카에서 mTLS 신원과 HTTP 경로(GET /metrics)를 인가받은 뒤 앱 컨테이너에 도달하는 2단 강제 흐름",
      lead="발신 Pod 요청은 목적지 노드 커널(L3/L4)과 목적지 Pod 안 Envoy(L7) 두 관문을 통과해야 앱에 닿습니다")

# ── Z-Order 1: 레인 배경 · 구분선 · 단계 헤더 ────────────────────────────────
for k, (lname, lsub) in enumerate(LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{yt}" width="{W - 24}" height="{LANE_H}" fill="{INK}" fill-opacity="0.025"/>')
    d.line(12, yt, W - 12, yt, RULE, 0.8)
    d.t(20, lane_mid(k) - 4, lname, 14, INK if k != 3 else BAD, KR, "start", 600)
    sub_fam = MONO if all(ord(ch) < 128 for ch in lsub) else KR
    d.t(20, lane_mid(k) + 16, lsub, 11 if sub_fam == MONO else 13, MUTED, sub_fam, "start")
d.line(12, LEGEND_TOP, W - 12, LEGEND_TOP, RULE, 0.8)
d.line(LABEL_COL_W, HEADER_Y + 4, LABEL_COL_W, LEGEND_TOP, RULE, 0.8)

# 단계 헤더 (원형 배지 rx=9 + 라벨, lane_top(0)=148 과 16px 이상 분리)
for j, (num, lab, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if is_focal else INFO
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y}" width="36" height="18" rx="9" '
               f'fill="{c}24" stroke="{c}" stroke-width="1.0"/>')
    d.t(cx, HEADER_Y + 13, num, 11, c, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, lab, 13, ACC if is_focal else MUTED, KR, "middle", 600)

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 교차 0, 대각선 0) ──────────────────
Y0M, Y1M, Y2M, Y3M = lane_mid(0), lane_mid(1), lane_mid(2), lane_mid(3)

# 1. 발신 Pod(L0, S0) -> 노드 커널 CNI 필터(L1, S1)
C01 = (node_x(0) + NODE_W + node_x(1)) // 2
d.path(f"M {node_x(0) + NODE_W + 2} {Y0M} H {C01 - 8} Q {C01} {Y0M} {C01} {Y0M + 8} "
       f"V {Y1M - 8} Q {C01} {Y1M} {C01 + 8} {Y1M} H {node_x(1) - 4}",
       INFO, 1.5, m="info")
d.t(C01 + 10, Y0M + 20, "1 도달", 13, INFO, KR, "start", 600)

# 2a. 노드 커널 CNI 필터(L1, S1) -> 목적지 Pod Envoy L7 인가(L2, S2) [통과 색상 OK 통일]
C12 = (node_x(1) + NODE_W + node_x(2)) // 2
d.path(f"M {node_x(1) + NODE_W + 2} {Y1M} H {C12 - 8} Q {C12} {Y1M} {C12} {Y1M + 8} "
       f"V {Y2M - 8} Q {C12} {Y2M} {C12 + 8} {Y2M} H {node_x(2) - 4}",
       OK, 1.6, m="ok")
d.t(C12 + 10, Y1M + 20, "2a 통과", 13, OK, KR, "start", 600)

# 2b. 노드 커널 CNI 필터(L1, S1) -> L3/L4 드롭(L3, S1) [직선 수직]
X1C = step_cx(1)
d.arrow([(X1C, node_y(1) + NODE_H + 2), (X1C, node_y(3) - 4)], BAD, "bad", 1.4, dash="5 4")
d.t(X1C + 10, Y2M + 4, "2b 드롭", 13, BAD, KR, "start", 600)

# 3a. 목적지 Pod Envoy L7 인가(L2, S2) -> 같은 Pod 앱 컨테이너(L2, S3) [수평 직선]
d.arrow([(node_x(2) + NODE_W + 2, Y2M), (node_x(3) - 4, Y2M)], OK, "ok", 1.5)
d.t((node_x(2) + NODE_W + node_x(3)) // 2, Y2M - 12, "3a 허용", 13, OK, KR, "middle", 600)

# 3b. 목적지 Pod Envoy L7 인가(L2, S2) -> L7 403 거부(L3, S3) [단일 L-path]
X2C = step_cx(2)
d.path(f"M {X2C} {node_y(2) + NODE_H + 2} V {Y3M - 8} Q {X2C} {Y3M} {X2C + 8} {Y3M} H {node_x(3) - 4}",
       BAD, 1.4, m="bad", dash="5 4")
d.t(X2C + 12, Y3M - 12, "3b 거부", 13, BAD, KR, "start", 600)

# ── Z-Order 3: 노드 카드 (빈 셀은 비워 둔다) ─────────────────────────────────
def flow_node(k, j, title, sub, tag, c=None, focal=False):
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, 6, "14", 1.4)
        tc = ACC
    else:
        d.tone(x, y, NODE_W, NODE_H, c, 6, "10", 1.1)
        tc = c
    d.t(cx, y + 20, title, 13, tc, KR, "middle", 600)
    sub_fam = MONO if all(ord(ch) < 128 or ch in '·:/-*' for ch in sub) else KR
    d.t(cx, y + 40, sub, 11 if sub_fam == MONO else 13, INK if focal else MUTED, sub_fam, "middle")
    tag_fam = MONO if all(ord(ch) < 128 or ch in '·:/-*' for ch in tag) else KR
    d.t(cx, y + 58, tag, 11 if tag_fam == MONO else 13, MUTED, tag_fam, "middle")

# Step 01: 발신 Pod (커널 레인 밖)
flow_node(0, 0, "목적지 :8080 요청", "prometheus-scraper", "TCP/IP 패킷", c=INFO)
# Step 02: 목적지 노드 커널 CNI 필터 + 드롭
flow_node(1, 1, "CNI L3/L4 필터", "iptables · eBPF", "라벨·IP·:8080", c=OK)
flow_node(3, 1, "L3/L4 드롭", "미허용 IP·포트", "응답 없음", c=BAD)
# Step 03: 목적지 Pod Envoy L7 인가 (FOCAL)
flow_node(2, 2, "Envoy L7 인가", "mTLS 신원 · URI", "AuthorizationPolicy", focal=True)
# Step 04: 같은 Pod 앱 처리 + 403 거부
flow_node(2, 3, "앱 컨테이너", "GET /metrics", "200 OK 응답", c=OK)
flow_node(3, 3, "L7 403 거부", "POST /admin 등", "Envoy 인가 거부", c=BAD)

# ── 범례 (내부 메타 용어 미노출) ────────────────────────────────────────────
d.legend(LEGEND_TOP + 12, [
    ("발신 요청", INFO),
    ("L3/L4 · L7 통과", OK),
    ("L7 인가 관문", ACC),
    ("드롭 · 403 거부", BAD),
])

d.save("24-01.l4-vs-l7-policy.svg")
print("ok gen-24-01.l4-vs-l7-policy")
