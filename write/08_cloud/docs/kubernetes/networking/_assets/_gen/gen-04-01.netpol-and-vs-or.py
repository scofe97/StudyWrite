#!/usr/bin/env python3
# 타입 스펙: type-er — YAML 필드 연결도(엔티티·필드·매칭 관계).
# 원문 필드 순서(namespaceSelector -> podSelector)를 유지하고, 같은 색 테두리·화살표로 AND(항목 1개)와 OR(항목 2개)의 매칭 범위 차이를 연결한다.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# 필드 연결도 확정 상수 (2026-12-07 기준)
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = 18
HEAD = 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS = 12
CW = 7.2

AND_YAML = """
ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          team: store
      podSelector:
        matchLabels:
          app: frontend
"""

OR_YAML = """
ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          team: store
    - podSelector:
        matchLabels:
          app: frontend
"""

NS_STORE_ROWS = [
    ("pod/web", "app: frontend"),
    ("pod/worker", "app: batch"),
]

NS_PAYMENTS_ROWS = [
    ("pod/ui", "app: frontend"),
    ("pod/api", "app: backend (보호 대상)"),
]

NS_OTHER_ROWS = [
    ("pod/probe", "app: frontend"),
]


def box_h(n_rows):
    return HEAD + n_rows * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


# Layout (4px grid)
W = 960
LX = 24
LW = 296
RX = 568
RW = 368

AND_Y = 104
AND_H = box_h(len(AND_YAML.strip("\n").split("\n")))
OR_Y = AND_Y + AND_H + 28
OR_H = box_h(len(OR_YAML.strip("\n").split("\n")))

STORE_Y = 104
STORE_H = box_h(len(NS_STORE_ROWS))  # 87
PAY_Y = STORE_Y + STORE_H + 49       # 240 (49px gap for OR1 arrow to ns: store container)
PAY_H = box_h(len(NS_PAYMENTS_ROWS)) # 87
OTHER_Y = PAY_Y + PAY_H + 37         # 364
OTHER_H = box_h(len(NS_OTHER_ROWS))  # 65

CONTENT_BOT = max(OR_Y + OR_H, OTHER_Y + OTHER_H)
LEGEND_Y = CONTENT_BOT + 28
H = LEGEND_Y + 52

d = D(
    W,
    H,
    "KUBERNETES · NETWORKPOLICY PEER SELECTOR",
    "Peer 셀렉터 AND 와 OR 매칭 범위 비교",
    "payments 네임스페이스의 보호 대상 pod/api(app: backend)에 적용한 ingress.from 규칙에서 AND(항목 1개)와 OR(항목 2개)이 선택하는 파드 집합 차이를 보여 주는 YAML 필드 연결도.",
    "대시(-) 하나 위치가 교집합(AND)을 합집합(OR)으로 바꾸어 의도 밖 네임스페이스·파드까지 선택한다",
)

# Softened highlight colors for YAML borders & arrows (3 status colors + 1 focal, no BAD red collision)
C_AND = mix(OK, PAPER2, HL_STROKE_MIX)
C_OR_NS = mix(WARN, PAPER2, HL_STROKE_MIX)
C_OR_POD = mix(INFO, PAPER2, HL_STROKE_MIX)
C_FOCAL = ACC

MK = {}
for col, nm in ((C_AND, "and"), (C_OR_NS, "orns"), (C_OR_POD, "orpod")):
    MK[col] = "p_" + nm
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{nm}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{col}"/></marker>',
    )


def hl(bx, cy, bw, col, sw=HL_SW):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{sw}"/>'
    )


def draw_yaml_box(bx, by, bw, title, body, marks, border_col=RULE, title_col=INK):
    rows = body.strip("\n").split("\n")
    h = box_h(len(rows))
    d.box(bx, by, bw, h, PAPER2, border_col, 1.1, 6)
    d.t(bx + TEXT_X, by + 22, title, 13, title_col, KR, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        mark = marks.get(n)
        if mark:
            col, sw = mark
            hl(bx, cy, bw, col, sw)
        ind = len(txt) - len(txt.lstrip())
        d.t(
            round(bx + TEXT_X + ind * CW, 1),
            cy + 4,
            txt.lstrip(),
            FS,
            INK if mark else MUTED,
            MONO,
            "start",
        )
    return h


def draw_ns_box(bx, by, bw, title, rows, row_marks, hdr_mark=None, border_col=RULE, border_sw=1.0, active_rows=None):
    h = box_h(len(rows))
    d.box(bx, by, bw, h, PAPER2, border_col, border_sw, 6)
    if hdr_mark:
        hl(bx, by + 18, bw, hdr_mark, 1.1)
    d.t(bx + TEXT_X, by + 22, title, 13, INK, KR, "start", 600)
    active_rows = active_rows or set()
    for n, (pod, lbl) in enumerate(rows, 1):
        cy = rc(by, n)
        col = row_marks.get(n)
        if col:
            hl(bx, cy, bw, col, 1.1)
        is_bright = bool(col) or (n in active_rows)
        lbl_col = INK if is_bright else MUTED
        d.t(bx + TEXT_X, cy + 4, pod, FS, lbl_col, MONO, "start")
        kr_lbl = any("가" <= ch <= "힣" for ch in lbl)
        d.t(bx + 132, cy + 4, lbl, 13 if kr_lbl else FS, lbl_col, KR if kr_lbl else MONO, "start")
    return h


# Left column: AND YAML & OR YAML (policy lives in ns: payments, protects pod/api)
draw_yaml_box(
    LX,
    AND_Y,
    LW,
    "AND · 항목 1개 (대상: payments/api)",
    AND_YAML,
    {
        3: (C_AND, 1.1),
        5: (C_AND, 1.1),
        6: (C_AND, 1.1),
        8: (C_AND, 1.1),
    },
    border_col=C_AND,
    title_col=OK,
)

# Focal 1 spot: row 6 `- podSelector:` in OR YAML uses ACC 1.4px
draw_yaml_box(
    LX,
    OR_Y,
    LW,
    "OR · 항목 2개 (대상: payments/api)",
    OR_YAML,
    {
        3: (C_OR_NS, 1.1),
        5: (C_OR_NS, 1.1),
        6: (C_FOCAL, 1.4),
        8: (C_OR_POD, 1.1),
    },
    border_col=RULE,
    title_col=WARN,
)

# Right column: 3 namespaces with pods
# ns: store outer box uses C_OR_NS border so OR1 arrow clearly selects the ENTIRE namespace (both web & worker)
draw_ns_box(
    RX,
    STORE_Y,
    RW,
    "ns: store (team: store · 전체 선택)",
    NS_STORE_ROWS,
    {1: C_AND, 2: C_OR_NS},
    hdr_mark=C_OR_NS,
    border_col=C_OR_NS,
    border_sw=1.4,
    active_rows={1, 2},
)

draw_ns_box(
    RX,
    PAY_Y,
    RW,
    "ns: payments (정책 소속)",
    NS_PAYMENTS_ROWS,
    {1: C_OR_POD},
    active_rows={2},
)

draw_ns_box(
    RX,
    OTHER_Y,
    RW,
    "ns: other (team: ops · 미매칭)",
    NS_OTHER_ROWS,
    {},
)

# Orthogonal connectors from left boxes (LR=320) to right boxes (RL=568) — zero crossings
LR = LX + LW  # 320
RL = RX       # 568

# 1. AND (team: store + app: frontend) -> ns: store / pod/web ONLY
and_out_y = rc(AND_Y, 5)
and_pod_y = rc(AND_Y, 8)
t_web_y = rc(STORE_Y, 1)
x_join = LR + 24  # 344
d.path(f"M {LR - HL_INSET} {and_out_y} L {x_join} {and_out_y} L {x_join} {and_pod_y} L {LR - HL_INSET} {and_pod_y}", C_AND, ARROW_SW)
x_mid1 = LR + 56  # 376
and_mid_y = (and_out_y + and_pod_y) // 2
d.arrow([(x_join, and_mid_y), (x_mid1, and_mid_y), (x_mid1, t_web_y), (RL + HL_INSET - 2, t_web_y)], C_AND, MK[C_AND], ARROW_SW)
d.t((x_mid1 + RL) // 2, t_web_y - 11, "AND 선택 · 1개 파드", 13, OK, KR, "middle", 600)

# 2. OR entry 1 (- namespaceSelector: team: store) -> ns: store WHOLE container (bottom edge)
or_ns_y = rc(OR_Y, 5)
x_mid2 = LR + 76      # 396
gap_y = STORE_Y + STORE_H + 25  # 216
store_bot_x = RX + 60           # 628
store_bot_y = STORE_Y + STORE_H + 3  # 194
d.arrow(
    [(LR - HL_INSET, or_ns_y), (x_mid2, or_ns_y), (x_mid2, gap_y), (store_bot_x, gap_y), (store_bot_x, store_bot_y)],
    C_OR_NS,
    MK[C_OR_NS],
    ARROW_SW,
)
d.t((x_mid2 + RL) // 2, gap_y - 11, "OR1 선택 · store 전체", 13, WARN, KR, "middle", 600)

# 3. OR entry 2 (- podSelector: app: frontend) -> ns: payments / pod/ui ONLY
or_pod_y = rc(OR_Y, 8)
t_ui_y = rc(PAY_Y, 1)
x_mid3 = LR + 176     # 496
d.arrow([(LR - HL_INSET, or_pod_y), (x_mid3, or_pod_y), (x_mid3, t_ui_y), (RL + HL_INSET - 2, t_ui_y)], C_OR_POD, MK[C_OR_POD], ARROW_SW)
d.t((LR + 12 + x_mid3) // 2, or_pod_y - 11, "OR2 선택 · payments 내", 13, INFO, KR, "middle", 600)

# Legend
d.legend(
    LEGEND_Y,
    [
        ("AND 교집합", OK),
        ("OR1 네임스페이스 전체", WARN),
        ("OR2 소속 NS 파드", INFO),
        ("대시 분리 지점", ACC),
    ],
)

out = os.path.join(ASSETS, "04-01.netpol-and-vs-or.svg")
d.save(out)
print("wrote", out, W, H)
