#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""1 TiB st1 볼륨(순차 1 MiB 기준)의 처리량 크레딧 버킷 충전(+40 MiB/s), 버스트 방출(250 MiB/s), 10분 fio, 83.2분 고갈 강등 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

W, H = 1000, 484
LABEL_W = 100
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 2
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 132
NODE_W = 132
NODE_H = 84
NODE_PAD = 24  # 24 + 84 + 24 = 132 (수직 화살표 길이 48px)
Y_END = Y_LANES + N_LANES * LANE_H  # 404
LEG_Y = 432
assert all(v % 4 == 0 for v in (W, H, LABEL_W, STEP_W, RIGHT_PAD, Y_START, HEADER_H, Y_LANES, LANE_H, NODE_W, NODE_H, NODE_PAD, Y_END, LEG_Y))
assert H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · ST1 BURST CREDIT BUCKET",
    "1 TiB st1 크레딧 버킷과 83.2분 버스트 고갈 흐름",
    "1 TiB st1 볼륨(순차 1 MiB 기준)의 크레딧 버킷(1 TiB)은 초당 +40 MiB/s로 충전되며 최대 250 MiB/s "
    "버스트 방출 시 순소진 -210 MiB/s가 발생합니다. 10분 fio 시점에는 잔량 88%로 250 MiB/s가 관측되지만 "
    "부하가 83.2분 지속돼 잔량 0%에 닿으면 기준선 40 MiB/s로 제한됩니다.",
    lead="1 TiB st1 · 순차 1 MiB 기준 · 10분 fio는 잔량 88% 버스트 구간만 보며 부하 지속 시 83.2분 뒤 강등됩니다",
)

# 1. 단계 헤더 (05 83.2m 가 유일한 강조 단계)
steps = [
    ("01", "REFILL", False),
    ("02", "BUCKET", False),
    ("03", "BURST", False),
    ("04", "10m FIO", False),
    ("05", "83.2m CAP", True),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨
lanes = [
    ("CREDIT", "크레딧", INFO),
    ("IO RATE", "실측 속도", ACC),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 54, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 76, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (수평 40px, 수직 48px -> 전부 직각)
h_arrows = [
    (0, 0, 1, "1", OK, "ok", 1.4, None, None),
    (0, 1, 2, "2", INFO, "info", 1.4, None, None),
    (0, 2, 3, "3a", WARN, "warn", 1.4, None, None),
    (0, 3, 4, "4", BAD, "bad", 1.4, None, None),
    (1, 2, 3, "3b", WARN, "warn", 1.4, None, None),
    (1, 3, 4, "5b", BAD, "bad", 1.3, "4 3", ("부하", "지속 시")),
]
for k, j1, j2, lbl, col, mk, sw, dash, sub in h_arrows:
    x1, _, w1, _ = node_rect(k, j1)
    x2, _, _, _ = node_rect(k, j2)
    cy = lane_cy(k)
    d.arrow([(x1 + w1, cy), (x2, cy)], col, mk, sw, dash)
    mx = (x1 + w1 + x2) // 2
    d.t(mx, cy - 12, lbl, 11, col, MONO, "middle", 700)
    if sub:
        d.t(mx, cy + 18, sub[0], 13, col, KR, "middle", 600)
        d.t(mx, cy + 34, sub[1], 13, col, KR, "middle", 600)

# 수직 화살표 2개: step 2 (크레딧 -> 버스트 방출), step 4 (고갈 -> 기준선 강등)
Y_DIV = Y_LANES + LANE_H  # 272
for j, lbl, col, mk, sw, dash, side_txt in [
    (2, None, INFO, "info", 1.3, "4 3", None),
    (4, "5a", ACC, "acc", 1.8, None, "고갈"),
]:
    _, y_top, _, h_top = node_rect(0, j)
    _, y_bot, _, _ = node_rect(1, j)
    cx = step_cx(j)
    d.arrow([(cx, y_top + h_top), (cx, y_bot)], col, mk, sw, dash)
    if lbl:
        d.t(cx - 10, Y_DIV + 17, lbl, 11, col, MONO, "end", 700)
    if side_txt:
        d.t(cx + 10, Y_DIV + 18, side_txt, 13, col, KR, "start", 700)

# 4. 노드 정의 (lane, step, title, l1, l2, focal, col)
nodes = [
    # Lane 0: 크레딧 버킷 상태
    (0, 0, "시작: 1 TiB st1", "순차 1 MiB 기준", "충전 +40 MiB/s", False, OK),
    (0, 1, "크레딧 버킷", "최대 용량", "1 TiB 적립", False, INFO),
    (0, 2, "버스트 소비", "250 − 40 순소진", "-210 MiB/s", False, WARN),
    (0, 3, "10분 잔량", "901 GiB 남음", "잔량 88%", False, WARN),
    (0, 4, "83.2분 고갈", "4,993초 경과", "잔량 0%", False, BAD),
    # Lane 1: 워크로드 실측 속도
    (1, 2, "버스트 방출", "연속 최대", "250 MiB/s", False, INFO),
    (1, 3, "10분 fio 지점", "버스트 중 측정", "250 MiB/s", False, WARN),
    (1, 4, "기준선 강등", "회복 전 제한", "40 MiB/s 상한", True, ACC),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col in (BAD, WARN):
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
        t_col = col
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    d.t(cx, y + 24, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 48, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    l2_col = col if col in (OK, WARN, BAD, ACC) else INFO
    d.t(cx, y + 70, l2, 13 if has_kr(l2) else 11, l2_col, KR if has_kr(l2) else MONO, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("충전 (+40)", OK),
        ("버킷·방출", INFO),
        ("버스트 소진", WARN),
        ("고갈 (0%)", BAD),
        ("기준선 강등", ACC),
    ],
)

out = ASSETS / "03-02.st1-burst-bucket.svg"
d.save(str(out))
print(f"wrote {out.name}")
