# 타입 스펙: type-data-flow
# 25-01 클러스터 외부 암호화와 동기화 — Sealed Secrets · External Secrets · SOPS 데이터 변환 흐름
# 본문: 세 가지 Out-of-Cluster 방식(Sealed Secrets, External Secrets Operator, SOPS+age)이
#   외부 원본을 Git 저장 형태로 바꾸고 복호화·동기화를 거쳐 클러스터 내 K8s Secret으로
#   변환하는 4단계 데이터 흐름과 공통 잔존 한계를 대조한다.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

# §2 파라미터 공식 기반 (W=968, 3 lanes x 4 steps — 4의 배수)
LABEL_COL_W = 112
STEP_SLOT_W = 208
LEFT_PAD = 12
RIGHT_PAD = 12
N_STEPS = 4
N_LANES = 3

W = LEFT_PAD + LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 968
HEADER_Y = 92
HEADER_H = 52
LANE_H = 112
NODE_W = 164
NODE_H = 84

LANE_TOP = [HEADER_Y + HEADER_H + k * LANE_H for k in range(N_LANES)]  # 144, 256, 368
STEP_CX = [LEFT_PAD + LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2 for j in range(N_STEPS)]  # 244, 444, 644, 844
LEG_Y = LANE_TOP[-1] + LANE_H + 16  # 496
H = LEG_Y + 52  # 548

d = D(W, H, "KUBERNETES PATTERNS · 25-01",
      "클러스터 외부 암호화·동기화 3방식 데이터 흐름",
      "Sealed Secrets, External Secrets Operator, SOPS+age 세 방식이 시크릿을 변환해 Git에 저장하고 복호화·동기화를 거쳐 K8s Secret을 만드는 4단계 데이터 흐름을 비교합니다.",
      lead="Git 저장 형태와 복호화 주체는 다르지만 세 방식 모두 클러스터 내 K8s Secret 생성으로 수렴합니다")

# ── 레인 배경·구분선 ──────────────────────────────────────────────────────────
for k in range(N_LANES):
    y0 = LANE_TOP[k]
    if k % 2 == 0:
        d.o.append(f'<rect x="{LEFT_PAD}" y="{y0}" width="{W - LEFT_PAD - RIGHT_PAD}" height="{LANE_H}" fill="{PAPER2}"/>')
    d.line(LEFT_PAD, y0, W - RIGHT_PAD, y0, RULE, 0.8)
d.line(LEFT_PAD, LANE_TOP[-1] + LANE_H, W - RIGHT_PAD, LANE_TOP[-1] + LANE_H, RULE, 0.8)
d.line(LEFT_PAD + LABEL_COL_W, HEADER_Y + HEADER_H, LEFT_PAD + LABEL_COL_W, LANE_TOP[-1] + LANE_H, RULE, 0.8)

# ── 단계 헤더 칩 (01~04, 중립 헤더 — focal은 데이터 셀 1곳만) ──────────────────
steps = [
    ("01", "원본 · 암호화 준비"),
    ("02", "Git 저장 형태"),
    ("03", "복호화 · 동기화"),
    ("04", "클러스터 결과"),
]
for j, (num, label) in enumerate(steps):
    cx = STEP_CX[j]
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y}" width="36" height="18" rx="9" fill="{INFO}22" stroke="{INFO}" stroke-width="1.0"/>')
    d.t(cx, HEADER_Y + 13, num, 11, INFO, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 35, label, 13, MUTED, KR, "middle", 600)

# ── 레인 라벨 ────────────────────────────────────────────────────────────────
lanes = [
    ("Sealed", "Secrets", "비대칭 봉인", INFO),
    ("External", "Secrets", "외부 SMS 풀", OK),
    ("SOPS", "+ age", "로컬·CI 복호화", INFO),
]
for k, (l1, l2, sub, c) in enumerate(lanes):
    cy = LANE_TOP[k] + LANE_H // 2
    lx = LEFT_PAD + LABEL_COL_W // 2
    d.t(lx, cy - 14, l1, 13, c, MONO, "middle", 600)
    d.t(lx, cy + 4, l2, 13, c, MONO, "middle", 600)
    d.t(lx, cy + 25, sub, 13, MUTED, KR, "middle")

# ── 가로 화살표 (노드보다 먼저 그린다) ────────────────────────────────────────
edge_labels = [
    ("A1", "A2", "A3"),
    ("B1", "B2", "B3"),
    ("C1", "C2", "C3"),
]
edge_colors = [
    (INFO, INFO, BAD),
    (OK, OK, BAD),
    (INFO, INFO, BAD),
]
mk_map = {INFO: "info", OK: "ok", ACC: "acc", BAD: "bad"}

for k in range(N_LANES):
    cy = LANE_TOP[k] + LANE_H // 2
    for j in range(N_STEPS - 1):
        x1 = STEP_CX[j] + NODE_W // 2 + 2
        x2 = STEP_CX[j + 1] - NODE_W // 2 - 2
        c = edge_colors[k][j]
        dash = "4 3" if (k == 1 and j == 0) else None
        d.arrow([(x1, cy), (x2, cy)], c, mk_map[c], 1.5, dash=dash)
        d.t((x1 + x2) // 2, cy - 12, edge_labels[k][j], 11, c, MONO, "middle", 600)
        if k == 1 and j == 0:
            d.t((x1 + x2) // 2, cy + 18, "참조", 12, c, KR, "middle")

# ── 노드 데이터 (3 lanes x 4 steps) ───────────────────────────────────────────
# (title, sub1, sub2, color, focal)
grid = [
    [
        ("kubeseal 봉인", "공개키 암호화", "AES-256 · RSA", INFO, False),
        ("SealedSecret", "db-credentials", "암호문 커밋", INFO, False),
        ("Controller 복호화", "클러스터 개인키", "상시 오퍼레이터 (내부)", INFO, False),
        ("K8s Secret", "Base64 저장", "RBAC·etcd 통제", BAD, False),
    ],
    [
        ("외부 SMS 등록", "AWS SM · Vault", "원본은 SMS에 유지", OK, False),
        ("ExternalSecret", "db-credentials", "참조 경로만 커밋", OK, False),
        ("ESO 주기 풀", "SecretStore (내부)", "refreshInterval: 1h", ACC, True),
        ("K8s Secret", "db-credentials-secrets", "RBAC·etcd 통제", BAD, False),
    ],
    [
        ("sops --encrypt", "age 공개키 · KMS", "값만 암호화", INFO, False),
        ("암호화 YAML", "키 평문 유지", "Git diff 가능", INFO, False),
        ("CI · CLI 복호화", "sops --decrypt", "컨트롤러 없음 (외부)", INFO, False),
        ("K8s Secret 적용", "kubectl apply -f -", "RBAC·etcd 통제", BAD, False),
    ],
]

for k in range(N_LANES):
    cy = LANE_TOP[k] + LANE_H // 2
    y = cy - NODE_H // 2
    for j in range(N_STEPS):
        title, sub1, sub2, c, focal = grid[k][j]
        cx = STEP_CX[j]
        x = cx - NODE_W // 2
        if focal:
            d.tone(x, y, NODE_W, NODE_H, ACC, 6, "14", 1.5)
            tc = ACC
        else:
            d.tone(x, y, NODE_W, NODE_H, c, 6, "0E", 1.1)
            tc = c
        d.t(cx, y + 24, ddx.fit(title, 14, NODE_W - 12, title), 14, tc, KR, "middle", 600)
        f1 = MONO if all(ord(ch) < 128 or ch in "· -:/" for ch in sub1) else KR
        s1_sz = 11 if f1 == MONO else 13
        d.t(cx, y + 48, ddx.fit(sub1, s1_sz, NODE_W - 10, sub1), s1_sz, INK, f1, "middle")
        f2 = MONO if all(ord(ch) < 128 or ch in "· -:/" for ch in sub2) else KR
        s2_sz = 11 if f2 == MONO else 13
        d.t(cx, y + 69, ddx.fit(sub2, s2_sz, NODE_W - 10, sub2), s2_sz, MUTED, f2, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("암호문 경로", INFO),
    ("외부 SMS 참조", OK),
    ("핵심 동기화", ACC),
    ("K8s Secret 잔존", BAD),
])

d.save("25-01.out-of-cluster-flows.svg")
print("ok gen-25-01.out-of-cluster-flows")
