# 타입 스펙: type-data-flow
# 13-01 외부 대상 수동 디스커버리 2트랙 대조 — 수동 EndpointSlice(Selector-less) vs ExternalName(CNAME)
# 원서 근거: Ch13 Ex 13-3/13-4 external-service(1.1.1.1, 2.2.2.2:8080, p.8-9) & Ex 13-5 database-service(p.10).
# 조건 정정: 내부 이름 HTTPS 호출 시 TLS SAN 불일치는 양쪽 공통이므로 상·하단 04 모두 표기.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

# ── §2 Layout formulas (2 레인 × 4 단계, 모두 4의 배수) ─────────────────────
LABEL_COL_W = 164
STEP_SLOT_W = 192
RIGHT_PAD = 28

LANES = [
    ("수동 EndpointSlice", "Selector-less", "external-service"),
    ("ExternalName", "database-service", None),
]

STEPS = [
    ("01", "Pod 호출", False),
    ("02", "CoreDNS 응답", False),
    ("03", "노드 프록시", True),
    ("04", "외부 목적지", False),
]

N_LANES, N_STEPS = len(LANES), len(STEPS)
W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD   # 960
HEADER_Y = 96
HEADER_H = 56
LANE_H = 124
LEGEND_TOP = HEADER_Y + HEADER_H + N_LANES * LANE_H   # 400
H = LEGEND_TOP + 64                                    # 464

NODE_W, NODE_H = 152, 84

def lane_top(k): return HEADER_Y + HEADER_H + k * LANE_H
def lane_mid(k): return lane_top(k) + LANE_H // 2
def step_cx(j): return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2
def node_x(j): return step_cx(j) - NODE_W // 2
def node_y(k): return lane_top(k) + (LANE_H - NODE_H) // 2

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "외부 대상 수동 디스커버리 — 수동 EndpointSlice 대 ExternalName",
      "상단 트랙은 수동 EndpointSlice(Selector-less) external-service가 CoreDNS A 레코드로 ClusterIP를 받아 "
      "kube-proxy를 거쳐 외부 IP(1.1.1.1·2.2.2.2:8080)로 DNAT·포트 리매핑하는 흐름, "
      "하단 트랙은 ExternalName database-service가 DNS CNAME만 반환해 앱이 상류 DNS 재조회로 외부 도메인에 "
      "직접 연결하는 흐름을 대조한다. 내부 이름 HTTPS 호출 시 TLS SAN 불일치는 양쪽 모두 공통 제약이다",
      lead="수동 EndpointSlice는 가상 IP로 DNAT 중계하고, ExternalName은 CNAME만 돌려주며 TLS SAN 주의는 양쪽 공통입니다")

# ── Z-Order 1: 레인 배경 · 구분선 · 단계 헤더 ────────────────────────────────
for k, (lname, lsub, lsub2) in enumerate(LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{yt}" width="{W - 24}" height="{LANE_H}" fill="{INK}" fill-opacity="0.025"/>')
    d.line(12, yt, W - 12, yt, RULE, 0.8)
    lfam = MONO if all(ord(ch) < 128 for ch in lname) else KR
    if lsub2:
        d.t(20, lane_mid(k) - 18, lname, 13, INK, lfam, "start", 600)
        d.t(20, lane_mid(k) + 4, lsub, 11, MUTED, MONO, "start")
        d.t(20, lane_mid(k) + 22, lsub2, 11, SOFT, MONO, "start")
    else:
        d.t(20, lane_mid(k) - 6, lname, 13, INK, lfam, "start", 600)
        d.t(20, lane_mid(k) + 16, lsub, 11, MUTED, MONO, "start")
d.line(12, LEGEND_TOP, W - 12, LEGEND_TOP, RULE, 0.8)
d.line(LABEL_COL_W, HEADER_Y + 4, LABEL_COL_W, LEGEND_TOP, RULE, 0.8)

for j, (num, lab, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if is_focal else INFO
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y}" width="36" height="18" rx="9" '
               f'fill="{c}24" stroke="{c}" stroke-width="1.0"/>')
    d.t(cx, HEADER_Y + 13, num, 11, c, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 38, lab, 13, ACC if is_focal else MUTED, KR, "middle", 600)

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 교차 0, 대각선 0) ──────────────────
Y0 = lane_mid(0)   # 214
Y1 = lane_mid(1)   # 338

# Track A: A1, A2 (FOCAL), A3
d.arrow([(node_x(0) + NODE_W + 4, Y0), (node_x(1) - 4, Y0)], INFO, "info", 1.5)
d.t((node_x(0) + NODE_W + node_x(1)) // 2, Y0 - 12, "A1", 12, INFO, MONO, "middle", 600)

d.arrow([(node_x(1) + NODE_W + 4, Y0), (node_x(2) - 4, Y0)], ACC, "acc", 1.6)
d.t((node_x(1) + NODE_W + node_x(2)) // 2, Y0 - 12, "A2", 12, ACC, MONO, "middle", 600)

d.arrow([(node_x(2) + NODE_W + 4, Y0), (node_x(3) - 4, Y0)], OK, "ok", 1.5)
d.t((node_x(2) + NODE_W + node_x(3)) // 2, Y0 - 12, "A3", 12, OK, MONO, "middle", 600)

# Track B: B1, B2 (Step 03 빈 셀 우회, 앱 재조회 주체 명시)
d.arrow([(node_x(0) + NODE_W + 4, Y1), (node_x(1) - 4, Y1)], INFO, "info", 1.5)
d.t((node_x(0) + NODE_W + node_x(1)) // 2, Y1 - 12, "B1", 12, INFO, MONO, "middle", 600)

d.arrow([(node_x(1) + NODE_W + 4, Y1), (node_x(3) - 4, Y1)], WARN, "warn", 1.5, dash="6 4")
d.t(step_cx(2), Y1 - 14, "B2 CNAME 재조회(CoreDNS)", 12, WARN, KR, "middle", 600)
d.t(step_cx(2), Y1 + 22, "프록시 우회 · 직결 · 포트 고정", 12, MUTED, KR, "middle")

# ── Z-Order 3: 노드 카드 (양쪽 04 모두 TLS SAN 공통 주의 표기) ───────────────
def is_ascii(s): return all(ord(c) < 128 or c in '·:/-→' for c in s)

def flow_node(k, j, title, sub, tag, c=None, focal=False):
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, 6, "14", 1.4)
        tc = ACC
    else:
        d.tone(x, y, NODE_W, NODE_H, c, 6, "10", 1.1)
        tc = c
    d.t(cx, y + 24, title, 13, tc, KR, "middle", 600)
    d.t(cx, y + 48, sub, 11 if is_ascii(sub) else 13, INK if focal else MUTED,
        MONO if is_ascii(sub) else KR, "middle")
    d.t(cx, y + 69, tag, 11 if is_ascii(tag) else 13, MUTED,
        MONO if is_ascii(tag) else KR, "middle")

flow_node(0, 0, "시작: 내부 Pod", "external-service", "TCP :80 호출", c=INFO)
flow_node(0, 1, "DNS A 레코드", "ClusterIP 반환", "고정 가상 IP", c=INFO)
flow_node(0, 2, "kube-proxy DNAT", "수동 EndpointSlice", ":80 → :8080", focal=True)
flow_node(0, 3, "외부 서버 수신", "1.1.1.1 · 2.2.2.2", "TLS SAN 공통 주의", c=OK)

flow_node(1, 0, "시작: 내부 Pod", "database-service", "내부 이름 호출", c=INFO)
flow_node(1, 1, "DNS CNAME", "my.database.", "example.com", c=WARN)
flow_node(1, 3, "외부 도메인 직결", "외부 IP 직접 접속", "TLS SAN 공통 주의", c=WARN)

# ── 범례 (W=960 내 여유 확보) ────────────────────────────────────────────────
d.legend(LEGEND_TOP + 16, [
    ("요청 · DNS A", INFO),
    ("VIP DNAT", ACC),
    ("외부 IP 전달", OK),
    ("CNAME 우회", WARN),
])

d.save("13-01.packet-path.svg")
print("ok gen-13-01.packet-path")
