#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — Kubernetes autoscaling/v2 HPA 15초 조정 루프의 3레인(Metrics API · HPA 컨트롤러 · Deployment /scale) × 4단계(SAMPLE · FILTER · 2-PASS · POLICY) 데이터 흐름. Unready 기동 20초 Pod C(450m)가 groupPods 필터로 1차 제외된 뒤 2차 0m 보정을 거쳐 desiredReplicas=4 로 갱신되는 실제 값 변환을 보인다. focal 은 2-Pass 계산(step 2 · node 1,2 · arrow 1→2) 1곳.
"""HPA autoscaling/v2 조정 루프 2-Pass 보정과 behavior 정책 게이트 데이터 흐름.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True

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


class D2(D):
    """공용 dd.py 수정 없이 요약·범례 한글을 13px 이상으로 유지한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


# ── Parametric Data Flow 좌표 공식 (3 lanes × 4 steps, 모든 좌표 4의 배수) ──
W, H = 960, 564
LABEL_W = 112
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
STEP_W = (W - LABEL_W - RIGHT_PAD) // N_STEPS  # 208
Y_HEAD = 96
HEAD_H = 48
Y_LANES = Y_HEAD + HEAD_H  # 144
LANE_H = 120
NODE_W = 168
NODE_H = 92
LEGEND_Y = Y_LANES + N_LANES * LANE_H + 12  # 516 (하단 여유 564 - 540 = 24px >= 16px)

assert W % 4 == 0 and H % 4 == 0
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_xy(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + (LANE_H - NODE_H) // 2


def node_center(k, j):
    return step_cx(j), Y_LANES + k * LANE_H + LANE_H // 2


d = D2(
    W,
    H,
    "DATA FLOW · 03-01 §1",
    "HPA 조정 루프 2-Pass 보정과 behavior 게이트",
    "15초 조정 루프에서 API 서버가 주는 입력(Ready Pod A 200m, B 225m, Unready 기동 20초 Pod C 450m, 요청량 250m, 목표 50%)이 groupPods 파드 분류, 2-Pass 0m 보정과 허용 오차 0.1 판정(ceil(3×1.12)=4), behavior 를 선언한 HPA 의 속도 상한(7)을 거쳐 Deployment/scale replicas를 3에서 4로 갱신하는 데이터 흐름.",
    lead="Unready 기동 20초 Pod C(450m)를 1차 제외·2차 0m 보정해 7개가 아닌 replicas=4 를 산출합니다",
)

# ── 1) 상단 단계 헤더 스트립 (01~04, focal 1곳: 03 2-PASS) ─────────────────
STEPS = [
    ("01", "SAMPLE", False),
    ("02", "FILTER", False),
    ("03", "2-PASS", True),
    ("04", "POLICY", False),
]

for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if focal else SOFT
    fill_op = "28" if focal else "1E"
    d.o.append(
        f'<rect x="{cx - 22}" y="{Y_HEAD + 2}" width="44" height="18" rx="9" '
        f'fill="{c}{fill_op}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(cx, Y_HEAD + 15, num, 10, ACC if focal else INK, MONO, "middle", 700)
    d.t(cx, Y_HEAD + 34, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# ── 2) 레인 배경·구분선·라벨 (3개 실행 계층) ──────────────────────────────
LANES = [
    ("API", "API 서버", INFO),
    ("HPA", "HPA 컨트롤러", ACC),
    ("TGT", "Deployment", OK),
]

for k, (code, name, col) in enumerate(LANES):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{INK}07"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 700)
    is_kr = any("가" <= ch <= "힣" for ch in name)
    d.t(LABEL_W // 2, ly + 66, name, 13 if is_kr else 12, INK, KR if is_kr else MONO, "middle", 600)

d.line(16, Y_LANES + N_LANES * LANE_H, W - RIGHT_PAD, Y_LANES + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, Y_HEAD, LABEL_W, Y_LANES + N_LANES * LANE_H, RULE, 0.8)

# ── 3) 화살표 (Z-order: 노드 상자보다 먼저 그린다, 대각선 금지) ────────────
x0, y0 = node_center(0, 0)
x1, y1 = node_center(1, 1)
x2, y2 = node_center(1, 2)
x3, y3 = node_center(1, 3)
x4, y4 = node_center(2, 3)

# (0,0) -> (1,1): 수평 후 수직 단일 꺾임 (API 서버 → groupPods)
corr_x = x1 - NODE_W // 2 - 16
d.arrow(
    [(x0 + NODE_W // 2, y0), (corr_x, y0), (corr_x, y1), (x1 - NODE_W // 2 - 2, y1)],
    INFO,
    "info",
    1.5,
)

# (1,1) -> (1,2): Focal 화살표
d.arrow([(x1 + NODE_W // 2, y1), (x2 - NODE_W // 2 - 2, y2)], ACC, "acc", 1.7)

# (1,2) -> (1,3): 2-Pass 결과 → behavior 정책 게이트
d.arrow([(x2 + NODE_W // 2, y2), (x3 - NODE_W // 2 - 2, y3)], OK, "ok", 1.5)

# (1,3) -> (2,3): behavior 게이트 → Deployment /scale 갱신 (수직 하강)
d.arrow([(x3, y3 + NODE_H // 2), (x4, y4 - NODE_H // 2 - 2)], OK, "ok", 1.5)

# ── 4) 노드 카드 (실제 수치·필드 변환 추적, 빈 셀은 비워 둔다) ─────────────
# (lane, step, role_tag, title, lines, col, focal)
NODES = [
    (
        0,
        0,
        "API",
        "시작: 15s 주기",
        (
            "A 200m · B 225m · C 450m",
            "C: Ready=False (20s)",
            "req 250m · 목표 50%",
        ),
        INFO,
        False,
    ),
    (
        1,
        1,
        "HPA",
        "1 파드 분류",
        (
            "Ready A·B (평균 85%)",
            "C: 1차 계산에서 제외",
            "기동 5m 이내 · 미준비",
        ),
        WARN,
        False,
    ),
    (
        1,
        2,
        "HPA",
        "2 2-Pass 계산",
        (
            "1차 A·B: 85% → 1.70",
            "2차 C=0m: 56% → 1.12",
            ">1.10 → ceil(3×1.12)=4",
        ),
        ACC,
        True,
    ),
    (
        1,
        3,
        "HPA",
        "3 behavior 게이트",
        (
            "behavior 선언 HPA 기준",
            "15s당 +4 또는 100%",
            "상한 7 ≥ 4 → 4 통과",
        ),
        OK,
        False,
    ),
    (
        2,
        3,
        "TGT",
        "4 /scale 갱신",
        (
            "spec.replicas: 3 → 4",
            "ReplicaSet 확장",
            "Pod D 생성",
        ),
        OK,
        False,
    ),
]


def est_width(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in txt)


for k, j, role_tag, title, lines, col, focal in NODES:
    nx, ny = node_xy(k, j)
    cx = step_cx(j)

    # 불투명 PAPER 바탕 먼저 깔아 뒤 선 마스킹
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.5)
    else:
        d.tone(nx, ny, NODE_W, NODE_H, col, r=6, op="10", sw=1.1)

    # 좌상단 3글자 role 배지 (rx=3, h=14 — dd-lint chip 기준 rx=4,h=18/20 회피)
    d.o.append(
        f'<rect x="{nx + 6}" y="{ny + 6}" width="26" height="14" rx="3" '
        f'fill="{col}26" stroke="none"/>'
    )
    d.t(nx + 19, ny + 16, role_tag, 8.5, col, MONO, "middle", 700)

    # 노드 제목 (13px KR)
    d.t(cx + 12, ny + 18, title, 13, ACC if focal else INK, KR, "middle", 700)

    # 데이터 변환 3줄 (폭 단언으로 상자 이탈·text-box 원천 차단)
    for li, line in enumerate(lines):
        is_kr = any("가" <= ch <= "힣" for ch in line)
        fsize = 13 if is_kr else 10.0
        fam = KR if is_kr else MONO
        # 한글+숫자 혼합 시 13px 폭이 NODE_W-12 넘지 않도록 검사
        if is_kr and est_width(line, fsize) > NODE_W - 10:
            fsize = 12
        assert est_width(line, fsize) <= NODE_W - 6, f"overflow: {line} ({est_width(line, fsize):.1f} > {NODE_W - 6})"
        ly = ny + 40 + li * 20
        fill_c = INK if (focal and li == 2) else MUTED
        if li == 0 and not focal:
            fill_c = INK
        d.t(cx, ly, line, fsize, fill_c, fam, "middle", 600 if fill_c == INK else 400)

# ── 5) 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("메트릭 수집", INFO),
        ("초기화 필터", WARN),
        ("2-Pass 보정", ACC),
        ("정책 통과 · 갱신", OK),
    ],
)

out = d.save(str(ASSETS / "03-01.hpa-reconcile-dataflow.svg"))
print("saved:", out)
