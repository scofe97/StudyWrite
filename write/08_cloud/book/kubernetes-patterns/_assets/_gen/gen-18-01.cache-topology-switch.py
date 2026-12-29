# 타입 스펙: type-data-flow
# 18-01 환경별 외부 토폴로지 은닉과 전환 — 동일 Memcached 프로토콜(localhost:11211) 기준
# 운영(Memcached 샤딩 프록시 -> 원격 캐시 노드 3대) 대 개발(로컬 memcached 대역 컨테이너 직접 실행)
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

# §2 파라미터 공식 기반 (W=960, 2 lanes x 3 steps)
LEFT_PAD = 12
RIGHT_PAD = 24
LABEL_COL_W = 136
NODE_W = 192
NODE_H = 88

# Pod 경계(step 0+1)와 외부(step 2) 사이에 화살표 라벨 여유 확보 (A2 TLS(선택) 비충돌)
STEP_CX = [272, 520, 828]  # node0: 176..368, node1: 424..616, node2: 732..924
POD_X, POD_W = 164, 464    # 164..628 (step 0+1 포함, step 2와 104px 간격)

W = 960
HEADER_Y = 92
HEADER_H = 52
LANE_H = 152

LANE_TOP = [HEADER_Y + HEADER_H + k * LANE_H for k in range(2)]  # 144, 296
LEG_Y = LANE_TOP[-1] + LANE_H + 16  # 464
H = LEG_Y + 52  # 516

d = D(W, H, "KUBERNETES PATTERNS · 18-01",
      "환경별 외부 토폴로지 은닉과 Ambassador 교체 흐름",
      "운영 환경에서는 App이 localhost:11211로 보낸 요청을 Prod Ambassador(Memcached 샤딩 프록시)가 원격 캐시 노드 3대로 분산하고, "
      "개발 환경에서는 같은 App과 localhost:11211을 유지한 채 Dev Ambassador(로컬 memcached 대역)가 Pod 안에서 직접 실행하는 비교 도식",
      lead="동일 Memcached 프로토콜(localhost:11211)을 유지한 채 Ambassador 컨테이너만 교체합니다")

# ── 레인 배경·구분선 ──────────────────────────────────────────────────────────
for k in range(2):
    y0 = LANE_TOP[k]
    if k % 2 == 0:
        d.o.append(f'<rect x="{LEFT_PAD}" y="{y0}" width="{W - LEFT_PAD - RIGHT_PAD}" height="{LANE_H}" fill="{PAPER2}"/>')
    d.line(LEFT_PAD, y0, W - RIGHT_PAD, y0, RULE, 0.8)
d.line(LEFT_PAD, LANE_TOP[-1] + LANE_H, W - RIGHT_PAD, LANE_TOP[-1] + LANE_H, RULE, 0.8)
d.line(LEFT_PAD + LABEL_COL_W, HEADER_Y + HEADER_H, LEFT_PAD + LABEL_COL_W, LANE_TOP[-1] + LANE_H, RULE, 0.8)

# ── Pod 경계 (Z-Order 1, 양쪽 레인 step 0+1 묶음) ────────────────────────────
for k in range(2):
    py = LANE_TOP[k] + 8
    ph = LANE_H - 16
    d.o.append(f'<rect x="{POD_X}" y="{py}" width="{POD_W}" height="{ph}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{INFO}" stroke-width="1.0" stroke-dasharray="6 4"/>')
    d.t(POD_X + 14, py + 20, "Pod 경계 · 공유 localhost", 12, MUTED, KR, "start", 600)

# ── 단계 헤더 칩 (01~03, focal: 02) ───────────────────────────────────────────
steps = [
    ("01", "앱 컨테이너 (불변)", False),
    ("02", "Ambassador (교체)", True),
    ("03", "외부 캐시 클러스터", False),
]
for j, (num, label, is_focal) in enumerate(steps):
    cx = STEP_CX[j]
    c = ACC if is_focal else INFO
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y}" width="36" height="18" rx="9" fill="{c}22" stroke="{c}" stroke-width="1.0"/>')
    d.t(cx, HEADER_Y + 13, num, 11, c, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, label, 13, ACC if is_focal else MUTED, KR, "middle", 600)

# ── 레인 라벨 ────────────────────────────────────────────────────────────────
lanes = [
    ("PROD", "운영 환경", "원격 분산 캐시", WARN),
    ("DEV", "개발 · 테스트", "로컬 대역 캐시", OK),
]
for k, (code, name, sub, c) in enumerate(lanes):
    cy = LANE_TOP[k] + LANE_H // 2
    lx = LEFT_PAD + LABEL_COL_W // 2
    d.t(lx, cy - 18, code, 12, c, MONO, "middle", 600)
    d.t(lx, cy + 4, name, 13, INK, KR, "middle", 600)
    d.t(lx, cy + 26, sub, 13, MUTED, KR, "middle")

# ── Z-Order 2: 직각 화살표 (노드보다 먼저) ───────────────────────────────────
# Prod: A1 (평문 INFO), A2 (샤딩·TLS focal ACC)
ny0 = LANE_TOP[0] + 44
cy0 = ny0 + NODE_H // 2  # 232
x01_a, x01_b = STEP_CX[0] + NODE_W // 2 + 2, STEP_CX[1] - NODE_W // 2 - 2
d.arrow([(x01_a, cy0), (x01_b, cy0)], INFO, "info", 1.5)
d.t((x01_a + x01_b) // 2, cy0 - 14, "A1 평문", 12, INFO, KR, "middle", 600)

x12_a, x12_b = STEP_CX[1] + NODE_W // 2 + 2, STEP_CX[2] - NODE_W // 2 - 2
d.arrow([(x12_a, cy0), (x12_b, cy0)], ACC, "acc", 1.6)
d.t((POD_X + POD_W + STEP_CX[2] - NODE_W // 2) // 2, cy0 - 14, "A2 TLS(선택)", 12, ACC, KR, "middle", 600)

# Dev: B1 (평문 INFO — A1과 동일 호출 색으로 정렬)
ny1 = LANE_TOP[1] + 44
cy1 = ny1 + NODE_H // 2  # 384
d.arrow([(x01_a, cy1), (x01_b, cy1)], INFO, "info", 1.5)
d.t((x01_a + x01_b) // 2, cy1 - 14, "B1 평문", 12, INFO, KR, "middle", 600)

# ── Z-Order 3: 노드 데이터 (빈 셀은 그리지 않음 — 스펙 규약) ───────────────
rows = [
    [
        (0, "App 컨테이너 (동일)", "시작: 캐시 키 조회", "localhost:11211", INFO, False),
        (1, "Prod Ambassador", "키 해시 샤딩 · (선택)TLS", "Memcached 샤딩 프록시", ACC, True),
        (2, "원격 캐시 노드 3대", "Shard 1 · 2 · 3", "동적 재구성 · 클러스터", WARN, False),
    ],
    [
        (0, "App 컨테이너 (동일)", "시작: 캐시 키 조회", "localhost:11211", INFO, False),
        (1, "Dev Ambassador", "로컬 memcached 직접 실행", "개발용 대역 · 외부 홉 없음", OK, False),
    ],
]

for k, lane_nodes in enumerate(rows):
    y = LANE_TOP[k] + 44
    for j, title, sub1, sub2, c, focal in lane_nodes:
        cx = STEP_CX[j]
        x = cx - NODE_W // 2
        if focal:
            d.tone(x, y, NODE_W, NODE_H, ACC, 6, "14", 1.5)
            tc = ACC
        else:
            d.tone(x, y, NODE_W, NODE_H, c, 6, "0E", 1.1)
            tc = c
        d.t(cx, y + 26, ddx.fit(title, 14, NODE_W - 14, title), 14, tc, KR, "middle", 600)
        f1 = MONO if all(ord(ch) < 128 or ch in "· -:/" for ch in sub1) else KR
        s1_sz = 12 if f1 == MONO else 12
        d.t(cx, y + 50, ddx.fit(sub1, s1_sz, NODE_W - 12, sub1), s1_sz, INK, f1, "middle")
        f2 = MONO if all(ord(ch) < 128 or ch in "· -:/" for ch in sub2) else KR
        s2_sz = 12 if f2 == MONO else 12
        d.t(cx, y + 74, ddx.fit(sub2, s2_sz, NODE_W - 12, sub2), s2_sz, MUTED, f2, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("불변 앱 호출", INFO),
    ("운영 프록시 (핵심)", ACC),
    ("원격 분산 캐시", WARN),
    ("개발 로컬 대역", OK),
])

d.save("18-01.cache-topology-switch.svg")
print("ok gen-18-01.cache-topology-switch")
