#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process — Endowus OOMKilled 5단계 수치 추적·처방 절차. 3개 실행·관측 레인(JVM·앱, cgroup·지표, NMT·덤프) × 5단계 열(01 OBSERVE · 02 COMPARE · 03 DIFF · 04 TRACE · 05 REMEDIATE)을 parametric 좌표 공식으로 배치한다. 4.37 GB 관측에서 memory.current ≈ 6.0 GB 대조 → ~1.63 GB/사각지대 ~0.60 GB 격차 산출 → NMT(G1 GC)와 힙 덤프(JImage·Artery·Netty) 분리(focal 1곳: 04 TRACE) → 2/4/8 GB 차등(50/60/70%)·Artery 프레임·풀 축소로 이어지는 흐름을 직각 화살표로 보인다.
"""OOMKilled 오프힙 격차 5단계 추적과 처방 프로세스 도식.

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
    """공용 dd.py 수정 없이 요약·범례 한글 크기와 좌우 여백 대칭을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 12, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 12.5, MUTED, KR, "start")
            tw = sum(12.5 if "가" <= ch <= "힣" else 7.8 for ch in lab)
            x += 36 + tw


# ── Parametric Process 좌표 공식 (3 lanes × 5 steps, 모든 기준 좌표 4의 배수) ──
W, H = 980, 576
LABEL_W = 108
RIGHT_PAD = 12
N_STEPS = 5
N_LANES = 3
STEP_W = (W - LABEL_W - RIGHT_PAD) // N_STEPS  # 172
Y_HEAD = 96
HEAD_H = 48
Y_LANES = Y_HEAD + HEAD_H  # 144
LANE_H = 124
NODE_W = 156
NODE_H = 96
LEGEND_Y = Y_LANES + N_LANES * LANE_H + 12  # 528 (하단 여유 576 - 552 = 24px >= 16px)

assert W % 4 == 0 and H % 4 == 0
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_xy(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + (LANE_H - NODE_H) // 2


def node_center(k, j):
    return step_cx(j), Y_LANES + k * LANE_H + LANE_H // 2


def est_width(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in txt)


d = D2(
    W,
    H,
    "PROCESS · 02-01 §6",
    "OOMKilled 오프힙 격차 5단계 추적과 처방",
    "Rebalance 파드 OOMKilled 발생 시 3개 관측·조치 레인(JVM·앱, cgroup 지표, NMT·덤프)을 거쳐 1 Heap 단독 관측(4.37 GB, Max 91% · 6 GB 73%, 원인 미상) → 2 cgroup 지표 대조(memory.current ≈ 6.0 GB, memory.max 도달, SIGKILL Exit 137) → 3 격차 산출(6.0 - 4.37 ≈ 1.63 GB, 관측 ~1.03 GB, 사각지대 ~0.60 GB) → 4 NMT와 힙 덤프 교차(G1 GC ~100~150 MB는 NMT, JImage 153 MB·Artery·Netty는 힙 덤프, focal 04 TRACE) → 5 헤드룸·풀 조정(2/4/8 GB 컨테이너별 50/60/70% 차등, Artery 프레임·풀 축소, 버퍼 풀 128 미만)으로 이어지는 5단계 프로세스 도식.",
    lead="Heap 4.37 GB 와 memory.current 6.0 GB 의 격차를 NMT(G1)·덤프(JImage·Artery·Netty)로 가른 뒤 차등 조정합니다",
)

# ── 1) focal 열 배경 강조 (04 TRACE: 미세 틴트로 시선 집중) ─────────────────
fx0 = LABEL_W + 3 * STEP_W
d.o.append(
    f'<rect x="{fx0}" y="{Y_HEAD}" width="{STEP_W}" height="{HEAD_H + N_LANES * LANE_H}" '
    f'fill="{ACC}09" stroke="none"/>'
)

# ── 2) 상단 단계 헤더 스트립 (01~05, focal 1곳: 04 TRACE) ───────────────────
STEPS = [
    ("01", "OBSERVE", False),
    ("02", "COMPARE", False),
    ("03", "DIFF", False),
    ("04", "TRACE", True),
    ("05", "REMEDIATE", False),
]

for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if focal else SOFT
    fill_op = "30" if focal else "1E"
    sw = "1.6" if focal else "1.0"
    bw = 52 if focal else 44
    d.o.append(
        f'<rect x="{cx - bw // 2}" y="{Y_HEAD + 2}" width="{bw}" height="18" rx="9" '
        f'fill="{c}{fill_op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    d.t(cx, Y_HEAD + 15, num, 10, ACC if focal else INK, MONO, "middle", 700)
    d.t(cx, Y_HEAD + 35, lab, 10.5, ACC if focal else MUTED, MONO, "middle", 700 if focal else 600)

# ── 3) 레인 배경·구분선·라벨 (3개 관측·조치 계층) ──────────────────────────
LANES = [
    ("APP", "JVM · 앱", OK),
    ("CG", "cgroup 지표", WARN),
    ("NMT", "NMT · 덤프", ACC),
]

for k, (code, name, col) in enumerate(LANES):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{INK}06"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 48, code, 10, col, MONO, "middle", 700)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_LANES + N_LANES * LANE_H, W - RIGHT_PAD, Y_LANES + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, Y_HEAD, LABEL_W, Y_LANES + N_LANES * LANE_H, RULE, 0.8)

# ── 4) 화살표 (노드 상자보다 먼저 그림, 우측 출구 → 상/하단 입구 직각) ──────
x0, y0 = node_center(0, 0)
x1, y1 = node_center(1, 1)
x2, y2 = node_center(1, 2)
x3, y3 = node_center(2, 3)
x4, y4 = node_center(0, 4)

# 1 → 2 (하향 단꺾임)
d.arrow(
    [(x0 + NODE_W // 2, y0), (x1, y0), (x1, y1 - NODE_H // 2 - 2)],
    WARN,
    "warn",
    1.5,
)

# 2 → 3 (같은 레인 수평 직결)
d.arrow(
    [(x1 + NODE_W // 2, y1), (x2 - NODE_W // 2 - 2, y2)],
    WARN,
    "warn",
    1.5,
)

# 3 → 4 (focal-in 하향 단꺾임)
d.arrow(
    [(x2 + NODE_W // 2, y2), (x3, y2), (x3, y3 - NODE_H // 2 - 2)],
    ACC,
    "acc",
    1.7,
)

# 4 → 5 (focal-out 상향 단꺾임 + 주석 1개)
d.arrow(
    [(x3 + NODE_W // 2, y3), (x4, y3), (x4, y4 + NODE_H // 2 + 2)],
    ACC,
    "acc",
    1.7,
)
d.o.append(f'<rect x="{x4 - 64}" y="{y1 + 2}" width="128" height="20" rx="3" fill="{PAPER}"/>')
d.t(x4, y1 + 16, "고정 오프힙 실측 반영", 11.5, ACC, KR, "middle", 600)

# ── 5) 노드 카드 (빈 셀 비움, 단계마다 실제 수치 흐름 표시) ────────────────
NODES = [
    (
        0,
        0,
        "APP",
        "1. Heap 관측",
        (
            "Heap 4.37 GB",
            "Max 91% / 6 GB 73%",
            "원인 미상 · 착시",
        ),
        BAD,
        False,
    ),
    (
        1,
        1,
        "CG",
        "2. 지표 대조",
        (
            "memory.current ≈ 6 GB",
            "memory.max 도달",
            "SIGKILL · Exit 137",
        ),
        WARN,
        False,
    ),
    (
        1,
        2,
        "CG",
        "3. 격차 산출",
        (
            "6.0 - 4.37 ≈ 1.63 GB",
            "관측 ~1.03 GB",
            "사각지대 ~0.60 GB",
        ),
        WARN,
        False,
    ),
    (
        2,
        3,
        "NMT",
        "4. NMT·덤프 교차",
        (
            "NMT: G1 ~100~150 MB",
            "덤프: JImage 153 MB",
            "덤프: Artery · Netty",
        ),
        ACC,
        True,
    ),
    (
        0,
        4,
        "APP",
        "5. 헤드룸·풀 조정",
        (
            "2/4/8 GB → 50/60/70%",
            "Artery 프레임·풀 축소",
            "버퍼 풀 < 128",
        ),
        OK,
        False,
    ),
]

for k, j, role_tag, title, lines, col, focal in NODES:
    nx, ny = node_xy(k, j)
    cx = step_cx(j)

    # 불투명 PAPER 바탕 먼저 깔아 뒤 선 마스킹
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="1E", sw=1.8)
    else:
        d.tone(nx, ny, NODE_W, NODE_H, col, r=6, op="10", sw=1.1)

    # 좌상단 3글자 role 배지 (rx=3, h=14)
    d.o.append(
        f'<rect x="{nx + 6}" y="{ny + 6}" width="26" height="14" rx="3" '
        f'fill="{col}26" stroke="none"/>'
    )
    d.t(nx + 19, ny + 16, role_tag, 8.5, col, MONO, "middle", 700)

    # 노드 제목 (12.5px KR, 배지 우측에서 시작해 충돌 방지)
    assert est_width(title, 12.5) <= NODE_W - 40, f"title overflow: {title} ({est_width(title, 12.5):.1f})"
    d.t(nx + 37, ny + 18, title, 12.5, ACC if focal else INK, KR, "start", 700)

    # 수치 추적 3줄 (한글 12px / ASCII 10.5px MONO)
    for li, line in enumerate(lines):
        is_kr = any("가" <= ch <= "힣" for ch in line)
        fsize = 12 if is_kr else 10.5
        fam = KR if is_kr else MONO
        assert est_width(line, fsize) <= NODE_W - 8, f"overflow: {line} ({est_width(line, fsize):.1f} > {NODE_W - 8})"
        ly = ny + 42 + li * 20
        if focal and li in (0, 1):
            fill_c, wt = INK, 600
        elif li == 0:
            fill_c, wt = INK, 600
        else:
            fill_c, wt = MUTED, 400
        d.t(cx, ly, line, fsize, fill_c, fam, "middle", wt)

# ── 6) 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("힙 단독 관측 · 미상", BAD),
        ("지표 대조 · 격차", WARN),
        ("NMT·덤프 분리", ACC),
        ("헤드룸 · 풀 축소", OK),
    ],
)

out = d.save(str(ASSETS / "02-01.oom-gap-diagnosis-flow.svg"))
print("saved:", out)
