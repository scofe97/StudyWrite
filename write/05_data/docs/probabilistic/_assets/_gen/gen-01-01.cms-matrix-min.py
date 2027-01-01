#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
"""Count-Min Sketch (d=3, w=5) 갱신과 최소값 조회(Point Query) 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 980, 544
LEG_Y = 496
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "DATA · 05_DATA/PROBABILISTIC · 01-01 · COUNT-MIN SKETCH",
    "Count-Min Sketch 갱신과 최솟값 조회 흐름",
    "키 ip_A(+1)가 3x5 카운터 행렬(행 합 N=26→27)에 유입되면 해시 h1=1, h2=3, h3=0 칸이 각각 1씩 증가한다. "
    "1행은 ip_X(+15)와 충돌해 19, 3행은 ip_Y(+7)와 충돌해 11이 되지만, 2행은 충돌 없이 4를 유지한다. "
    "점 질의는 세 행의 최솟값 min(19, 4, 11) = 4를 택해 충돌 과대추정을 걸러낸다.",
    lead="시작: (ip_A, +1) 유입 (실제 3→4회 · 행 합 N=26→27) · 축소 행렬 d=3, w=5 기준 충돌과 min 복원",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 13
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="22" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 21, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


# 1. Zones (56px corridors between zones so labels never touch borders)
zone(16, 96, 184, 376, "1 · 입력·해시", MUTED)
zone(256, 96, 444, 376, "2 · d×w 행렬 (3×5)", MUTED)
zone(756, 96, 208, 376, "3 · Point Query", MUTED)

RY = [248, 332, 416]  # stride = 84; cells occupy ry-22..ry+22
CELL_X0 = 332
CELL_W = 68
CELL_H = 44
CELL_STRIDE = 72  # 5 cells: 332..688

# 2. Orthogonal connectors (drawn behind all boxes)
# Step 1: Trigger -> 3 hash boxes via left vertical bus
d.arrow([(44, 184), (44, RY[0]), (64, RY[0])], INFO, "info", 1.4)
d.arrow([(44, 184), (44, RY[1]), (64, RY[1])], INFO, "info", 1.4)
d.arrow([(44, 184), (44, RY[2]), (64, RY[2])], INFO, "info", 1.4)

# Step 2: Hash boxes (x=184) -> Matrix row headers (x=272)
d.arrow([(184, RY[0]), (272, RY[0])], WARN, "warn", 1.5)
d.arrow([(184, RY[1]), (272, RY[1])], OK, "ok", 1.5)
d.arrow([(184, RY[2]), (272, RY[2])], WARN, "warn", 1.5)

# Step 3: Matrix rows right edge (x=688) -> Point Query focal box (x=772..948, y=264..392)
d.arrow([(688, RY[0]), (728, RY[0]), (728, 288), (772, 288)], WARN, "warn", 1.5)
d.arrow([(688, RY[1]), (772, RY[1])], OK, "ok", 1.6)
d.arrow([(688, RY[2]), (728, RY[2]), (728, 372), (772, 372)], WARN, "warn", 1.5)

# 3. Zone 1 boxes
d.box(32, 132, 152, 52, PAPER2, INFO, 1.2)
d.t(108, 154, "시작: ip_A (+1)", 13, INFO, KR, "middle", 600)
d.t(108, 174, "실제 빈도 3 → 4", 13, MUTED, KR, "middle")

hash_specs = [
    (RY[0], "h1(ip_A) = 1", WARN),
    (RY[1], "h2(ip_A) = 3", OK),
    (RY[2], "h3(ip_A) = 0", WARN),
]
for ry, htxt, c in hash_specs:
    d.box(64, ry - 20, 120, 40, PAPER2, c, 1.1)
    d.t(124, ry + 5, htxt, 12, INK, MONO, "middle", 600)

# 4. Zone 2: Column headers & Matrix rows
for col in range(5):
    cx = CELL_X0 + col * CELL_STRIDE + CELL_W / 2
    d.t(cx, 158, f"col {col}", 12, MUTED, MONO, "middle", 600)

# Reachable 4-key stream invariant (N=26 -> N=27 across all d=3 rows):
#   ip_A: 3->4 @ (1, 3, 0), ip_X: 15 @ (1, 1, 2), ip_Y: 7 @ (3, 0, 0), ip_W: 1 @ (4, 4, 3)
_before_rows = [[0, 18, 0, 7, 1], [7, 15, 0, 3, 1], [10, 0, 15, 1, 0]]
_after_rows = [[0, 19, 0, 7, 1], [7, 15, 0, 4, 1], [11, 0, 15, 1, 0]]
assert all(sum(r) == 26 for r in _before_rows), "CMS row sums before update must equal N=26"
assert all(sum(r) == 27 for r in _after_rows), "CMS row sums after update must equal N=27"
assert min(_after_rows[0][1], _after_rows[1][3], _after_rows[2][0]) == 4

rows_data = [
    ("h1", RY[0], ["0", "18→19", "0", "7", "1"], 1, WARN, "ip_X(+15) 충돌"),
    ("h2", RY[1], ["7", "15", "0", "3→4", "1"], 3, OK, "충돌 없음"),
    ("h3", RY[2], ["10→11", "0", "15", "1", "0"], 0, WARN, "ip_Y(+7) 충돌"),
]
for rname, ry, vals, hit_col, hit_c, note in rows_data:
    d.box(272, ry - 20, 48, 40, PAPER2, RULE, 1.0)
    d.t(296, ry + 5, rname, 12, INK, MONO, "middle", 600)
    for col, val in enumerate(vals):
        x = CELL_X0 + col * CELL_STRIDE
        if col == hit_col:
            d.tone(x, ry - 22, CELL_W, CELL_H, hit_c, r=6, op="18", sw=1.4)
            d.t(x + CELL_W / 2, ry + 5, val, 12, hit_c, MONO, "middle", 700)
        else:
            d.box(x, ry - 22, CELL_W, CELL_H, PAPER2, RULE, 0.9)
            d.t(x + CELL_W / 2, ry + 5, val, 12, MUTED, MONO, "middle")
    hx = CELL_X0 + hit_col * CELL_STRIDE + CELL_W / 2
    nx = max(376, min(628, hx))
    d.t(nx, ry + 38, note, 13, hit_c, KR, "middle")

# 5. Zone 3: Focal Point Query box (ONLY 1 ACC element in diagram)
d.tone(772, 264, 176, 128, ACC, r=6, op="14", sw=1.5)
d.t(860, 294, "최솟값 선택", 13, ACC, KR, "middle", 600)
d.t(860, 324, "min(19, 4, 11)", 12, INK, MONO, "middle", 600)
d.t(860, 354, "= 4 (추정 빈도)", 13, OK, KR, "middle", 600)
d.t(860, 378, "실제값 4보다 작지 않음", 13, MUTED, KR, "middle")

d.box(772, 408, 176, 48, PAPER2, RULE, 1.0)
d.t(860, 428, "단방향 오차 보장", 13, INK, KR, "middle", 600)
d.t(860, 448, "f(x) ≤ f̂(x)", 12, MUTED, MONO, "middle")

# 6. Step labels in open corridors (no mask rects colliding with zone borders)
d.t(56, 208, "1 해시", 13, INFO, KR, "start", 600)
d.t(228, RY[0] - 12, "2 갱신", 13, WARN, KR, "middle", 600)
d.t(228, RY[1] - 12, "+1", 12, OK, MONO, "middle", 600)
d.t(228, RY[2] - 12, "+1", 12, WARN, MONO, "middle", 600)
d.t(728, 232, "3 조회", 13, MUTED, KR, "middle", 600)

# 7. Legend
d.legend(
    LEG_Y,
    [
        ("입력 유입", INFO),
        ("충돌 과대추정", WARN),
        ("무충돌 최솟값", OK),
        ("min 추정 연산", ACC),
    ],
)

out_path = ASSETS / "01-01.cms-matrix-min.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
