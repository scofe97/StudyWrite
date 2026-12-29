# 타입 스펙: type-dp-security-matrix
# 24-01 Ingress 셀렉터 조합 매트릭스 — 원서 Table 24-1 및 AND/OR 분리 대조 (5열 반증 포함)
# 원서 근거: Ch24 Table 24-1(p.9), Example 24-3(p.7), Kubernetes NetworkPolicy from[] AND/OR 규칙.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

# ── §2 Layout formulas (좌표 산출, 모두 4의 배수) ────────────────────────────
LEFT_PAD, RIGHT_PAD = 12, 16
COMP_COL_W, COMP_ROLE_GAP = 224, 12
ROLE_COL_W, ROLE_COL_GAP = 140, 8
HEADER_H, ROW_H, ROW_STRIDE = 56, 56, 64

ROLES = [
    ("같은 NS · 매칭", "Pod 라벨 일치"),
    ("같은 NS · 비매칭", "Pod 라벨 불일치"),
    ("매칭 타 NS · 매칭", "NS·Pod 모두 일치"),
    ("매칭 타 NS · 비매칭", "타 NS 라벨만 일치"),
    ("비매칭 타 NS · 매칭", "타 NS · Pod만 일치"),
]

ROWS = [
    ("ingress: []", "허용 규칙 없음 (기본 거부)"),
    ("podSelector 단독", "namespaceSelector 생략"),
    ("namespaceSelector 단독", "podSelector 생략"),
    ("같은 원소 병기 [AND]", "항목 1개에 ns·pod 병기"),
    ("별도 원소 분리 [OR]", "각각 - 로 항목 2개 분리"),
]

N_ROLES, N_ROWS = len(ROLES), len(ROWS)
W = (LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP
     + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD)   # 996
HEADER_Y = 96
def row_y(k): return HEADER_Y + HEADER_H + 16 + k * ROW_STRIDE
ROWS_BOTTOM = row_y(N_ROWS - 1) + ROW_H
LEGEND_Y = ROWS_BOTTOM + 24
H = LEGEND_Y + 48

COMP_COL_X = LEFT_PAD
def role_col_x(j): return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)
def role_col_cx(j): return role_col_x(j) + ROLE_COL_W // 2

d = D(W, H, "KUBERNETES PATTERNS · 24-01",
      "Ingress 셀렉터 조합별 허용·차단 매트릭스",
      "NetworkPolicy ingress 규칙 형태(빈 목록, podSelector 단독, namespaceSelector 단독, "
      "같은 원소 AND 병기, 별도 대시 원소 OR 분리)에 따라 발신지 5종(비매칭 타 NS의 매칭 Pod 포함)이 "
      "허용 또는 차단되는 판정 격자",
      lead="정책 소속 NS에는 매칭 타 NS 라벨이 없다고 가정하며, 대시(-) 하나가 교집합(AND)을 합집합(OR)으로 바꿉니다")

# ── 헤더행 ──────────────────────────────────────────────────────────────────
d.box(COMP_COL_X, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 24, "Ingress 규칙 형태", 14, INK, KR, "middle", 600)
d.t(COMP_COL_X + COMP_COL_W // 2, HEADER_Y + 44, "from[] 셀렉터 구성", 13, SOFT, KR)

for j, (name, sub) in enumerate(ROLES):
    d.box(role_col_x(j), HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
    d.t(role_col_cx(j), HEADER_Y + 24, name, 13, INK, KR, "middle", 600)
    d.t(role_col_cx(j), HEADER_Y + 44, sub, 13, SOFT, KR)

# ── 데이터행 (행 × 열, 커넥터 없음, focal 정확히 1셀) ───────────────────────
GRID = [
    # 0. ingress: []
    [("차단", None, BAD, False), ("차단", None, BAD, False),
     ("차단", None, BAD, False), ("차단", None, BAD, False),
     ("차단", None, BAD, False)],
    # 1. podSelector 단독
    [("허용", "같은 NS 한정", OK, False), ("차단", None, BAD, False),
     ("차단", None, BAD, False), ("차단", None, BAD, False),
     ("차단", "정책 NS 밖", BAD, False)],
    # 2. namespaceSelector 단독
    [("차단", None, BAD, False), ("차단", None, BAD, False),
     ("허용", "NS 전체 허용", OK, False), ("허용", "NS 전체 허용", OK, False),
     ("차단", None, BAD, False)],
    # 3. 같은 원소 병기 [AND] — FOCAL at col 2
    [("차단", None, BAD, False), ("차단", None, BAD, False),
     ("허용 (AND)", "최소 교차 허용", ACC, True), ("차단", None, BAD, False),
     ("차단", None, BAD, False)],
    # 4. 별도 원소 분리 [OR]
    [("허용 (OR)", "의도 밖 개방", WARN, False), ("차단", None, BAD, False),
     ("허용", None, OK, False), ("허용 (OR)", "타 NS 전 Pod", WARN, False),
     ("차단", "정책 NS 밖", BAD, False)],
]

for k, (label, sub) in enumerate(ROWS):
    y = row_y(k)
    d.box(COMP_COL_X, y, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    lbl_fam = MONO if all(ord(ch) < 128 for ch in label) else KR
    sub_fam = MONO if all(ord(ch) < 128 for ch in sub) else KR
    d.t(COMP_COL_X + 12, y + 24, label, 13, INK, lbl_fam, "start", 600)
    d.t(COMP_COL_X + 12, y + 44, sub, 13, MUTED, sub_fam, "start")

    for j, (val, vsub, c, is_focal) in enumerate(GRID[k]):
        x = role_col_x(j)
        cx = role_col_cx(j)
        if is_focal:
            d.tone(x, y, ROLE_COL_W, ROW_H, ACC, 4, "14", 1.4)
            d.t(cx, y + 24, val, 14, ACC, KR, "middle", 600)
            d.t(cx, y + 44, vsub, 13, ACC, KR, "middle")
        else:
            d.tone(x, y, ROLE_COL_W, ROW_H, c, 4, "10", 0.9)
            if vsub:
                d.t(cx, y + 24, val, 14, c, KR, "middle", 600)
                d.t(cx, y + 44, vsub, 13, MUTED, KR, "middle")
            else:
                d.t(cx, y + 34, val, 14, c, KR, "middle", 600)

# ── 범례 (내부 메타 용어 미노출) ────────────────────────────────────────────
d.legend(LEGEND_Y, [
    ("허용", OK),
    ("차단", BAD),
    ("OR 과잉 개방 주의", WARN),
    ("최소 권한 AND", ACC),
])

d.save("24-01.selector-matrix.svg")
print("ok gen-24-01.selector-matrix")
