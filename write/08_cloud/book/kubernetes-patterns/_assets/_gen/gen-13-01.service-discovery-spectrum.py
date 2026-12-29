# 타입 스펙: type-dp-security-matrix
# 13-01 Service Discovery 7가지 메커니즘 스펙트럼 매트릭스 (Table 13-1 및 본문 7행 표와 1:1 정렬)
# 원서 근거: Ch13 Table 13-1(p.20), Internal/Manual/Outside/Application Layer(p.3-19).
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

# ── §2 Layout formulas (모든 좌표 4의 배수) ─────────────────────────────────
LEFT_PAD, RIGHT_PAD = 12, 20
COMP_COL_W, COMP_ROLE_GAP = 196, 12
ROLE_COL_W, ROLE_COL_GAP = 172, 12
HEADER_H, ROW_H, ROW_STRIDE = 52, 48, 56

ROLES = [
    ("호출자 위치", "클라이언트 범위"),
    ("대상 위치", "라우팅 목적지"),
    ("계층 · 메커니즘", "L4 / L7 / DNS"),
    ("결과 · 트레이드오프", "전달 결과와 제약"),
]

ROWS = [
    ("1 ClusterIP", "기본 내부 Service"),
    ("2 수동 EndpointSlice", "Selector-less Service"),
    ("3 ExternalName", "DNS CNAME 별칭"),
    ("4 Headless Service", "clusterIP: None"),
    ("5 NodePort", "포트 :30000~32767"),
    ("6 LoadBalancer", "클라우드 L4 LB"),
    ("7 Ingress", "kind: Ingress"),
]

N_ROLES, N_ROWS = len(ROLES), len(ROWS)
W = (LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP
     + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD)  # 964
HEADER_Y = 96
def row_y(k): return HEADER_Y + HEADER_H + 16 + k * ROW_STRIDE
ROWS_BOTTOM = row_y(N_ROWS - 1) + ROW_H                                  # 548
LEGEND_Y = ROWS_BOTTOM + 24                                              # 572
H = LEGEND_Y + 48                                                        # 620

COMP_COL_X = LEFT_PAD
def role_col_x(j): return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)
def role_col_cx(j): return role_col_x(j) + ROLE_COL_W // 2

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "호출 위치와 대상이 정하는 Service Discovery 스펙트럼",
      "클러스터 안팎의 호출자 위치, 내부·외부 대상, L4·L7·DNS 계층에 따라 "
      "ClusterIP, 수동 EndpointSlice(Selector-less), ExternalName, Headless Service, "
      "NodePort, LoadBalancer, Ingress 7가지 디스커버리 메커니즘의 반환값과 역할을 대조한 매트릭스",
      lead="누가 어디서 부르는지에 따라 가상 IP, Pod IP 배열, CNAME, L7 라우팅으로 메커니즘이 갈립니다")

# ── 헤더행 (한글 13~14px 로 kr-ratio >= 1.3% 충족) ───────────────────────────
d.box(COMP_COL_X, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 22, "메커니즘", 14, INK, KR, "middle", 600)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 41, "리소스 · 핵심 설정", 13, SOFT, KR)

for j, (name, sub) in enumerate(ROLES):
    d.box(role_col_x(j), HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
    d.t(role_col_cx(j), HEADER_Y + 22, name, 13, INK, KR, "middle", 600)
    sub_fam = MONO if all(ord(ch) < 128 for ch in sub) else KR
    d.t(role_col_cx(j), HEADER_Y + 41, sub, 12 if sub_fam == MONO else 13, SOFT, sub_fam)

# ── 데이터행 (커넥터 없음, focal 정확히 1셀, 본문 표 1~7행과 순서 일치) ──────
GRID = [
    [("클러스터 안 Pod", INFO, False), ("내부 selector Pod", INFO, False),
     ("L4 가상 IP", INFO, False), ("단일 VIP · DNAT", OK, False)],
    [("클러스터 안 Pod", INFO, False), ("외부 IP · 포트", WARN, False),
     ("L4 가상 IP", INFO, False), ("VIP · 포트 리매핑", OK, False)],
    [("클러스터 안 Pod", INFO, False), ("외부 도메인", WARN, False),
     ("DNS 별칭 전용", WARN, False), ("CNAME · 프록시 없음", WARN, False)],
    [("클러스터 안 Pod", INFO, False), ("개별 Pod 직결", INFO, False),
     ("DNS A·AAAA 목록", INFO, False), ("Pod IP 배열 반환", OK, False)],
    [("클러스터 밖", WARN, False), ("내부 selector Pod", INFO, False),
     ("L4 모든 노드 포트", WARN, False), ("기본 SNAT · Local", WARN, False)],
    [("클러스터 밖", WARN, False), ("내부 selector Pod", INFO, False),
     ("L4 공인 LB", WARN, False), ("서비스당 LB 1개", WARN, False)],
    [("클러스터 밖", WARN, False), ("다수 내부 Service", INFO, False),
     ("L7 HTTP 라우팅", ACC, True), ("단일 IP 경로 분기", OK, False)],
]

for k, (label, sub) in enumerate(ROWS):
    y = row_y(k)
    d.box(COMP_COL_X, y, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    lbl_fam = MONO if all(ord(ch) < 128 for ch in label) else KR
    d.t(COMP_COL_X + 12, y + 21, label, 13, INK, lbl_fam, "start", 600)
    sub_fam = MONO if all(ord(ch) < 128 for ch in sub) else KR
    d.t(COMP_COL_X + 12, y + 40, sub, 12 if sub_fam == MONO else 13, MUTED, sub_fam, "start")

    for j, (val, c, is_focal) in enumerate(GRID[k]):
        x = role_col_x(j)
        cx = role_col_cx(j)
        if is_focal:
            d.tone(x, y, ROLE_COL_W, ROW_H, ACC, 4, "14", 1.4)
            d.t(cx, y + 20, val, 13, ACC, KR, "middle", 600)
            d.t(cx, y + 39, "단일 LB fan-out", 13, ACC, KR, "middle")
        else:
            d.tone(x, y, ROLE_COL_W, ROW_H, c, 4, "10", 0.9)
            d.t(cx, y + 29, val, 13, c, KR, "middle", 600 if j == 3 else 400)

# ── 범례 ───────────────────────────────────────────────────────────────────
d.legend(LEGEND_Y, [
    ("내부 · DNS", INFO),
    ("전달 · 반환 결과", OK),
    ("외부 · 제약", WARN),
    ("L7 단일 진입", ACC),
])

d.save("13-01.service-discovery-spectrum.svg")
print("ok gen-13-01.service-discovery-spectrum")
