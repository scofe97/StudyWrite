# 타입 스펙: type-er
# 26-01 RoleBinding이 Subject 3종과 Role을 잇는 YAML 필드 연결도 (원서 Ex 26-1·26-6·26-7 기반)
# 본문: 중앙 RoleBinding(dev-rolebinding)의 subjects[]가 좌측 Subject 3종(User: alice, Group: developers,
#   ServiceAccount: default/contractor)을 가리키고, 불변 roleRef(kind·name·apiGroup)가 우측 같은 네임스페이스
#   Role(developer-ro)을 참조한다. Role의 rules는 apiGroups: [""], resources(pods·services), verbs(get·list·watch)다.
# 배치 결정: 좌측 Subject 상자는 RoleBinding의 각 주체 name 행과 같은 y좌표에 맞춰 수평 직선으로 연결하고,
#   우측 Role 상자는 metadata.namespace를 2행에 두어 수평 경계선과 roleRef 연결선이 교차하지 않게 배치했다.
# 스타일 상수: 2026-12-07 확정 기준(gen-09-04.secret-field-links.py) ROW=22, HL_H=18, HL_STROKE_MIX=0.55 준수.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ---- 필드 쌍 강조 스타일 (확정 기준) ----
HL_INSET = 8
TEXT_X = 14
ROW = 22
HL_H = 18
HEAD = 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 11, 6.4

# 좌측 Subject 행은 중앙 RB 행 6(User) · 9(Group) · 12(ServiceAccount) 와 수평 정렬되도록 빈 줄 포함
# (apiGroup 값은 중앙 RoleBinding YAML에 전수 표기해 글자 예산 600자 이하 유지)
SUBJ_ROWS = [
    "User: alice",
    "  외부 인증 사용자",
    "",
    "Group: developers",
    "  소속 그룹",
    "",
    "ServiceAccount: contractor",
    "  namespace: default",
]

RB_ROWS = [
    "metadata:",
    "  name: dev-rolebinding",
    "  namespace: default",
    "subjects:",
    "- kind: User",
    "  name: alice",
    "  apiGroup: rbac.authorization.k8s.io",
    "- kind: Group",
    "  name: developers",
    "  apiGroup: rbac.authorization.k8s.io",
    "- kind: ServiceAccount",
    "  name: contractor",
    "  namespace: default",
    '  apiGroup: ""',
    "roleRef: # immutable (수정 불가)",
    "  kind: Role",
    "  name: developer-ro",
    "  apiGroup: rbac.authorization.k8s.io",
]

ROLE_ROWS = [
    "metadata:",
    "  namespace: default",
    "  name: developer-ro",
    "rules:",
    '- apiGroups: [""]',
    "  resources:",
    "  - pods",
    "  - services",
    "  verbs:",
    "  - get",
    "  - list",
    "  - watch",
]

# 좌표 (모두 4의 배수)
LX, LW = 24, 276
CX, CW_BOX = 356, 280
RX, RW = 696, 240

CY = 100
SY = 210   # Left row 1(y=253) == Center row 6(y=253)
RY = 122   # Right row 2(y=187) == Center row 3(y=187)

RB_H = HEAD + len(RB_ROWS) * ROW + BOT
LEG_Y = CY + RB_H + 20
LEG_Y = ((LEG_Y + 3) // 4) * 4
W = 960
H = LEG_Y + 48

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 26-01",
    "RoleBinding이 Subject와 Role을 잇는 YAML 필드 연결",
    "중앙 RoleBinding(dev-rolebinding)의 subjects가 좌측 User·Group·ServiceAccount를 가리키고, "
    "불변 roleRef(kind·name·apiGroup)가 우측 동일 네임스페이스 Role(developer-ro)의 규칙을 연결하는 필드 연결도.",
    lead="같은 색 테두리가 한 쌍이며 화살표는 참조하는 쪽(RoleBinding)에서 대상(Subject·Role)으로 향합니다",
)

C_SUBJ, C_NS, C_REF, C_RULE = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, WARN, ACC, OK))
MK = {}
for _c, _n in ((C_SUBJ, "subj"), (C_NS, "ns"), (C_REF, "ref"), (C_RULE, "rule")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
        f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def draw_yaml(bx, by, bw, title, rows, marks, title_kr=False):
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 13 if title_kr else 12, INK, KR if title_kr else MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        if not txt:
            continue
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        stripped = txt.lstrip()
        ind = len(txt) - len(stripped)
        x0 = round(bx + TEXT_X + ind * CW, 1)
        fill = INK if col else MUTED
        # YAML 시퀀스 '- ' 는 별도 토큰으로 분리해 불릿 오탐을 방지한다
        if stripped.startswith("- "):
            d.t(x0, cy + 4, "-", FS, fill, MONO, "start")
            d.t(round(x0 + 2 * CW, 1), cy + 4, stripped[2:], FS, fill, MONO, "start")
        elif " (" in stripped and any("가" <= ch <= "힣" for ch in stripped):
            head, tail = stripped.split(" (", 1)
            d.t(x0, cy + 4, head, FS, fill, MONO, "start")
            d.t(round(x0 + (len(head) + 1) * CW + 4, 1), cy + 4, "(" + tail, 12, MUTED, KR, "start")
        elif any("가" <= ch <= "힣" for ch in stripped):
            d.t(x0, cy + 4, stripped, 13, fill, KR, "start")
        else:
            d.t(x0, cy + 4, stripped, FS, fill, MONO, "start")
    return h


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


# ── 상자 렌더링 ──────────────────────────────────────────────────────────────
draw_yaml(LX, SY, LW, "Subject 3종 (요청 주체)", SUBJ_ROWS, {1: C_SUBJ, 4: C_SUBJ, 7: C_SUBJ}, title_kr=True)

draw_yaml(
    CX, CY, CW_BOX, "RoleBinding · dev-rolebinding", RB_ROWS,
    {3: C_NS, 6: C_SUBJ, 9: C_SUBJ, 12: C_SUBJ, 15: C_REF, 16: C_REF, 17: C_REF, 18: C_REF},
)

draw_yaml(
    RX, RY, RW, "Role · developer-ro", ROLE_ROWS,
    {2: C_NS, 3: C_REF, 5: C_RULE, 7: C_RULE, 8: C_RULE, 10: C_RULE, 11: C_RULE, 12: C_RULE},
)

# ── 연결선 (교차 없음 · 수평 y 정렬) ─────────────────────────────────────────
LR = LX + LW
CL = CX
CR = CX + CW_BOX
RL = RX

# 파랑(INFO): RoleBinding.subjects[] → 좌측 Subject 3종 (직선 수평 3개)
for rb_row, subj_row in ((6, 1), (9, 4), (12, 7)):
    y = rc(CY, rb_row)
    link([(CL + HL_INSET, y), (LR - HL_INSET + 2, y)], C_SUBJ)

# 노랑(WARN): RoleBinding.metadata.namespace → Role.metadata.namespace (직선 수평 y=187)
link([(CR - HL_INSET, rc(CY, 3)), (RL + HL_INSET - 2, rc(RY, 2))], C_NS)

# 주황(ACC): RoleBinding.roleRef.name (행 17) → Role.metadata.name (행 3)
X_REF = CR + 32
link(
    [
        (CR - HL_INSET, rc(CY, 17)),
        (X_REF, rc(CY, 17)),
        (X_REF, rc(RY, 3)),
        (RL + HL_INSET - 2, rc(RY, 3)),
    ],
    C_REF,
)

# ── 범례 ─────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("주체 연결", C_SUBJ),
        ("동일 NS 경계", C_NS),
        ("불변 roleRef", C_REF),
        ("허용 규칙 (rules)", C_RULE),
    ],
)

d.save("26-01.rbac-binding-model.svg")
print("ok gen-26-01.rbac-binding-model", W, H)
