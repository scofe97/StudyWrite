#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""데이터 정합성 배치 감사·대사 파이프라인의 가드레일·스냅샷 대사·재검증·보정 흐름.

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

W, H = 1000, 508
LABEL_W = 84
STEP_W = 180
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 52
Y_LANES = Y_START + HEADER_H  # 148
LANE_H = 100
NODE_W = 132
NODE_H = 76
NODE_PAD = (LANE_H - NODE_H) // 2  # 12
Y_END = Y_LANES + N_LANES * LANE_H  # 448
LEG_Y = 464
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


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
    "DATA FLOW · BATCH RECONCILIATION PIPELINE",
    "데이터 정합성 배치 감사·대사 파이프라인",
    "규칙·메타데이터·EXPLAIN 사전 검증에서 시작해 실패 시 경보 중단하고, 동시성 세마포어·타임아웃 가드를 통과한 뒤 "
    "Read Replica·DW 스냅샷에서 복제 지연 워터마크로 대사를 실행한다. 0건이면 정상 종료하고 불일치 후보만 "
    "드리프트 재검증 큐를 거쳐 지연 해소 종료 또는 경보·승인·대사 원장 기록으로 분기되는 데이터 흐름.",
    lead=None,
)
d.t(
    12,
    76,
    "규칙 검증과 동시성·타임아웃 가드로 운영 DB를 보호한 뒤 스냅샷 대사와 재검증 큐로 지연 오탐과 실제 파손을 분리합니다",
    13,
    MUTED,
    KR,
    "start",
)

# 1. 단계 헤더 (01..05, 02 GUARD 가 유일한 강조 노드)
steps = [
    ("01", "VALIDATE", False),
    ("02", "GUARD", True),
    ("03", "SNAPSHOT", False),
    ("04", "RECHECK", False),
    ("05", "RESOLVE", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 12, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 32, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨
lanes = [
    ("제어·가드", "CONTROL", INFO),
    ("대사·검증", "EXECUTE", WARN),
    ("경보·보정", "ACTION", BAD),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 4, ly + 40, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 62, name, 13, INK, KR, "middle", 600)

d.line(12, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order: 노드 사각형보다 먼저, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x14, y14, w14, h14 = node_rect(1, 4)
x24, y24, w24, h24 = node_rect(2, 4)

# 1: (0,0) 규칙·메타 검증 -> (0,1) 동시성·타임아웃 가드
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], INFO, "info", 1.5)
mx1 = (x00 + w00 + x01) // 2
d.t(mx1, lane_cy(0) - 16, "1", 12, INFO, MONO, "middle", 600)

# 2 (Focal arrow): (0,1) 오른쪽 -> 빈 셀 (0,2) 통과 -> (1,2) 상단 진입
d.arrow([(x01 + w01, lane_cy(0)), (step_cx(2), lane_cy(0)), (step_cx(2), y12)], ACC, "acc", 1.6)
mx2 = (x01 + w01 + step_cx(2)) // 2
d.o.append(f'<rect x="{mx2 - 44}" y="{lane_cy(0) - 34}" width="88" height="22" rx="4" fill="{PAPER}"/>')
d.t(mx2, lane_cy(0) - 18, "2 실행 허가", 13, ACC, KR, "middle", 600)

# 1-fail: (0,0) 사전 검증 실패 -> 짧은 점선 종료 출구
d.arrow([(step_cx(0), y00 + h00), (step_cx(0), y00 + h00 + 48)], BAD, "bad", 1.3, dash="4 3")
ex1_y = y00 + h00 + 48
d.o.append(
    f'<rect x="{step_cx(0) - 62}" y="{ex1_y}" width="124" height="32" rx="6" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(step_cx(0), ex1_y + 21, "실패 · 경보 중단", 13, BAD, KR, "middle", 600)

# 3: (1,2) 복제본·DW 스냅샷 -> (1,3) 드리프트 재검증 큐
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], WARN, "warn", 1.5)
mx3 = (x12 + w12 + x13) // 2
d.t(mx3, lane_cy(1) - 14, "3", 12, WARN, MONO, "middle", 600)
d.t(mx3, lane_cy(1) + 20, "불일치", 13, WARN, KR, "middle", 600)
d.t(mx3, lane_cy(1) + 35, "후보", 13, WARN, KR, "middle", 600)

# 3-zero: (1,2) 불일치 0건 -> 짧은 점선 정상 종료 출구
d.arrow([(step_cx(2), y12 + h12), (step_cx(2), y12 + h12 + 48)], OK, "ok", 1.3, dash="4 3")
ex3_y = y12 + h12 + 48
d.o.append(
    f'<rect x="{step_cx(2) - 62}" y="{ex3_y}" width="124" height="32" rx="6" '
    f'fill="{OK}14" stroke="{OK}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(step_cx(2), ex3_y + 21, "0건 · 정상 종료", 13, OK, KR, "middle", 600)

# 4a (일시 지연 해소): (1,3) 드리프트 재검증 큐 -> (1,4) 오탐 제외
d.arrow([(x13 + w13, lane_cy(1)), (x14, lane_cy(1))], OK, "ok", 1.5)
mx4a = (x13 + w13 + x14) // 2
d.t(mx4a, lane_cy(1) - 14, "4a", 12, OK, MONO, "middle", 600)
d.t(mx4a, lane_cy(1) + 20, "지연", 13, OK, KR, "middle", 600)
d.t(mx4a, lane_cy(1) + 35, "해소", 13, OK, KR, "middle", 600)

# 4b (파손 확정): (1,3) 하단 -> 빈 셀 (2,3) -> (2,4) 좌측 진입
d.arrow([(step_cx(3), y13 + h13), (step_cx(3), lane_cy(2)), (x24, lane_cy(2))], BAD, "bad", 1.5)
mx4b = (step_cx(3) + x24) // 2
d.o.append(f'<rect x="{mx4b - 44}" y="{lane_cy(2) - 34}" width="88" height="22" rx="4" fill="{PAPER}"/>')
d.t(mx4b, lane_cy(2) - 18, "4b 파손 확정", 13, BAD, KR, "middle", 600)

# 4. 노드 정의 (빈 셀은 그리지 않음)
nodes = [
    (0, 0, "시작: 규칙 검증", "information_schema", "타입·EXPLAIN 확인", False, INFO),
    (0, 1, "동시성·타임아웃", "세마포어·큐 제한", "stmt·lock timeout", True, ACC),
    (1, 2, "스냅샷 대사 실행", "Replica·DW 격리", "청크·Lag 워터마크", False, WARN),
    (1, 3, "드리프트 재검증", "최종 일관성 대기", "2차 스냅샷 확인", False, WARN),
    (1, 4, "일시 지연 해소", "차이 해소 확인", "오탐 제외·종료", False, OK),
    (2, 4, "경보·대사 원장", "자동·수동 분기", "승인·원장 기록", False, BAD),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = col if col in (WARN, OK, BAD) else INK

    d.t(cx, y + 22, title, 13 if has_kr(title) else 11, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 44, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 64, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

# 5. 범례 (구분선 우측 끝을 레인 구분선 W-RIGHT_PAD 와 정렬, 한글 13px 로 kr-ratio 준수)
legend_items = [
    ("사전 검증", INFO),
    ("보호 가드", ACC),
    ("스냅샷·재검증", WARN),
    ("지연 해소", OK),
    ("파손 경보·원장", BAD),
]
d.line(12, LEG_Y, W - RIGHT_PAD, LEG_Y, RULE, 0.8)
d.t(12, LEG_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 88
for lab, col in legend_items:
    d.o.append(
        f'<rect x="{lx}" y="{LEG_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{col}22" stroke="{col}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEG_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 48 + len(lab) * 14

out = ASSETS / "03-01.reconciliation-pipeline.svg"
d.save(str(out))
print("wrote", out.name)
