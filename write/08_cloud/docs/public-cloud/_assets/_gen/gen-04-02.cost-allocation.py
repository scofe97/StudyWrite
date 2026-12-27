#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""OpenCost 비용 배분 파이프라인: 클라우드 단가와 Prometheus 지표를 결합해 Namespace·Showback 비용 산출.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 44


W, H = 1000, 632
LABEL_W = 96
STEP_W = 176
RIGHT_PAD = 24
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

TRIGGER_Y = 104
Y_START = 120
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 164
LANE_H = 132
NODE_W = 144
NODE_H = 104
NODE_PAD = (LANE_H - NODE_H) // 2  # 14
Y_END = Y_LANES + N_LANES * LANE_H  # 560
LEG_Y = 584
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = Canvas(
    W,
    H,
    "DATA FLOW · OPENCOST COST ALLOCATION",
    "OpenCost 파드·네임스페이스 비용 배분 흐름",
    "1분 주기 수집(시작: 1m 주기 수집)으로 1 COLLECT 단계에서 Pricing API·CUR(m6i.2xlarge, $0.384/h, 8 vCPU·32 GiB)와 "
    "KSM·cAdvisor 원천을 모은 뒤 2a·2b 경로로 2 PREPARE 단계의 노드 자원 단가(CPU $0.03125/h, RAM $0.00419/h)와 "
    "Prometheus 1m 시계열을 준비합니다. 이어 3a 자원 단가와 3b req·usage 시계열을 3 ALLOCATE 단계의 OpenCost 엔진이 "
    "max(req, use) 공식으로 결합하고, 4 경로로 4 BREAKDOWN 단계의 ns=payments($0.173/h), ns=search($0.096/h), "
    "__idle__($0.115/h)를 분해한 뒤 5 경로로 5 REPORT 단계의 Showback·배부(shareIdle=true, payments $0.247/h, search $0.137/h)로 전달합니다.",
    lead="m6i.2xlarge($0.384/h) 기준 · 클라우드 단가와 Prometheus 지표를 max(req, use)로 결합해 배부합니다",
)

# 0. 시작 요청(트리거) — 1 COLLECT 열 상단에 배치
d.t(step_cx(0), TRIGGER_Y, "시작: 1m 주기 수집", 13, INFO, KR, "middle", 600)

# 1. 단계 헤더 (1..5, 3 ALLOCATE 가 유일한 Focal)
steps = [
    ("1", "COLLECT", False),
    ("2", "PREPARE", False),
    ("3", "ALLOCATE", True),
    ("4", "BREAKDOWN", False),
    ("5", "REPORT", False),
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
    d.t(cx, Y_START + 33, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨
lanes = [
    ("클라우드", "CLOUD", INFO),
    ("클러스터", "METRICS", INFO),
    ("비용 배분", "FINOPS", ACC),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 52, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 76, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 교차 0건, 직각 배선 + 2a..5 흐름 번호)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)

# Lane 0: 2a (0,0)->(0,1), 그리고 3a (0,1)->(2,2) 우측 상단 진입 (교차 회피)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], INFO, "info", 1.5)
d.t((x00 + w00 + x01) // 2, lane_cy(0) - 10, "2a", 11, INFO, MONO, "middle", 600)

d.arrow(
    [(x01 + w01, lane_cy(0)), (step_cx(2) + 32, lane_cy(0)), (step_cx(2) + 32, y22)],
    INFO,
    "info",
    1.5,
)
d.t((x01 + w01 + step_cx(2) + 32) // 2, lane_cy(0) - 10, "3a", 11, INFO, MONO, "middle", 600)

# Lane 1: 2b (1,0)->(1,1), 그리고 Focal 교차 레인 화살표 3b (1,1)->(2,2) 좌측 상단 진입
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)
d.t((x10 + w10 + x11) // 2, lane_cy(1) - 10, "2b", 11, INFO, MONO, "middle", 600)

d.arrow(
    [(x11 + w11, lane_cy(1)), (step_cx(2) - 28, lane_cy(1)), (step_cx(2) - 28, y22)],
    ACC,
    "acc",
    1.8,
)
# 유일한 라벨 화살표 (빈 셀 (1,2) 안쪽, 주황 수평선 위·파랑 수직선 왼쪽에 배치)
lbl_cx = step_cx(2) - 40
lbl_y = lane_cy(1) - 20
d.o.append(f'<rect x="{lbl_cx - 52}" y="{lbl_y - 14}" width="104" height="20" rx="4" fill="{PAPER}"/>')
d.t(lbl_cx, lbl_y, "3b req · usage", 11, ACC, MONO, "middle", 600)

# Lane 2: 4 (2,2)->(2,3), 5 (2,3)->(2,4)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], WARN, "warn", 1.5)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 10, "4", 11, WARN, MONO, "middle", 600)

d.arrow([(x23 + w23, lane_cy(2)), (x24, lane_cy(2))], OK, "ok", 1.5)
d.t((x23 + w23 + x24) // 2, lane_cy(2) - 10, "5", 11, OK, MONO, "middle", 600)

# 4. 노드 정의: (lane, step, title, lines, focal, col)
nodes = [
    (0, 0, "Pricing API·CUR", ["m6i.2xlarge", "$0.384/h", "8 vCPU · 32 GiB"], False, INFO),
    (0, 1, "노드 자원 단가", ["CPU $0.03125/h", "RAM $0.00419/h", "가중 비율 정규화"], False, INFO),
    (1, 0, "KSM · cAdvisor", ["req 5.4C · 24Gi", "use 2.1C · 17Gi", "파드·노드 원천"], False, INFO),
    (1, 1, "Prometheus", ["requests · usage", "working_set", "1m 시계열 저장"], False, INFO),
    (2, 2, "OpenCost 엔진", ["max(req, use)", "× 자원 시간 단가", "Idle·Shared 배분"], True, ACC),
    (2, 3, "Namespace 비용", ["payments $0.173/h", "search $0.096/h", "__idle__ $0.115/h"], False, WARN),
    (2, 4, "Showback · 배부", ["shareIdle=true", "payments $0.247/h", "search $0.137/h"], False, OK),
]

for k, j, title, lines, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.2)
        t_col = WARN
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 23, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    ys = [y + 46, y + 67, y + 88]
    for idx, line in enumerate(lines):
        kr = has_kr(line)
        sz = 13 if kr else 11
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ys[idx], line, sz, lc, KR if kr else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("단가·지표 수집", INFO),
        ("OpenCost 엔진", ACC),
        ("Namespace 분해", WARN),
        ("Showback·배부", OK),
    ],
)

out = ASSETS / "04-02.cost-allocation.svg"
d.save(str(out))
print(f"wrote {out.name}")
