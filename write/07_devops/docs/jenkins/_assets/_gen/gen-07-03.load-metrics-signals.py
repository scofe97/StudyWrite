# 타입 스펙: type-data-flow
# 3절 네 지표 그룹과 부하별 병목 신호 — 대량 트리거·무거운 빌드·Controller GC 병목 3경로의 지표 반응과 병목 위치 판별
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 488
d = D(W, H, "JENKINS · LOAD SIGNALS",
      "부하 유형별 네 지표 그룹 반응 흐름",
      "대량 트리거, 무거운 빌드, Controller GC 병목 3경로에서 큐·Executor·빌드·JVM 지표가 반응하는 순서와 병목 판별",
      lead="같은 빌드 지연이라도 먼저 움직이는 지표 조합이 다름 · 선행 신호로 Controller 와 Agent 병목 분리")

# ── 1. 파라미터 기반 레이아웃 좌표 산출 (type-data-flow §2) ───────────────
LABEL_W = 128
NODE_W = 172
NODE_H = 64
GAP_X = 24
START_X = LABEL_W + 12      # 140
STEP_STRIDE = NODE_W + GAP_X # 196 -> 마지막 끝: 140 + 3*196 + 172 = 900
HEADER_Y = 92
LANE_Y0 = 144
LANE_H = 96

steps = [
    ("01", "부하 유입", False),
    ("02", "선행 지표", False),
    ("03", "병목 위치", True),
    ("04", "다음 확인", False),
]

lanes = [
    ("A 대량 트리거", "요청 폭주", WARN, "A", [
        ("수백 건 동시 유입", "quiet period 대기", WARN, False),
        ("queue.size ↑↑", "buildable 낮음", WARN, False),
        ("Controller 힙 압박", "큐 아이템 누적", WARN, False),
        ("유예 만료 · 힙 여유", "중복 병합 여부", None, False),
    ]),
    ("B 무거운 빌드", "연산 과부하", INFO, "B", [
        ("빌드 스크립트 과부하", "Executor 전면 점유", INFO, False),
        ("in-use = count", "building.duration ↑", INFO, False),
        ("Agent 자원 포화", "최대 처리율 도달", INFO, False),
        ("Agent OS 자원", "Job별 지연 지표", None, False),
    ]),
    ("C GC 병목", "단일 JVM 정지", BAD, "C", [
        ("힙 부족 · STW 정지", "maintain() 중단", BAD, False),
        ("in-use < count", "buildable↑ · gc.time↑", BAD, False),
        ("스케줄링 정지", "빈 슬롯 배정 불가", ACC, True),
        ("GC 로그 · 힙 덤프", "동시 파이프라인 수", None, False),
    ]),
]


def step_x(j):
    return START_X + j * STEP_STRIDE


def step_cx(j):
    return step_x(j) + NODE_W / 2


def lane_top(k):
    return LANE_Y0 + k * LANE_H


def node_top(k):
    return lane_top(k) + (LANE_H - NODE_H) // 2


# ── 2. 배경 레인 줄무늬 및 구분선 ────────────────────────────────────────
for k in range(len(lanes)):
    ly = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)
d.line(16, lane_top(len(lanes)), W - 16, lane_top(len(lanes)), RULE, 0.8)
d.line(LABEL_W, LANE_Y0, LABEL_W, lane_top(len(lanes)), RULE, 0.8)


# ── 3. 상단 단계 헤더 칩 (pill rx=9, chip 규칙 회피) ──────────────────────
for j, (num, label, is_focal) in enumerate(steps):
    cx = step_cx(j)
    bg = f"{ACC}28" if is_focal else f"{INK}14"
    fg = ACC if is_focal else INK
    lfg = ACC if is_focal else MUTED
    d.o.append(f'<rect x="{cx - 18:.0f}" y="{HEADER_Y}" width="36" height="18" rx="9" fill="{bg}"/>')
    d.t(cx, HEADER_Y + 13, num, 11, fg, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, label, 12, lfg, KR, "middle", 600)


# ── 4. 연결선 (Connectors) — z-order 상 노드보다 먼저 그림 ───────────────
for k, (_, _, lcol, pref, nodes) in enumerate(lanes):
    cy = node_top(k) + NODE_H // 2
    for j in range(len(steps) - 1):
        x1 = step_x(j) + NODE_W
        x2 = step_x(j + 1)
        is_focal_edge = (k == 2 and j == 1)
        ec = ACC if is_focal_edge else (lcol if j < 2 else MUTED)
        mk = "acc" if is_focal_edge else ("warn" if ec == WARN else ("info" if ec == INFO else ("bad" if ec == BAD else "ar")))
        d.arrow([(x1, cy), (x2, cy)], c=ec, m=mk, sw=1.5 if is_focal_edge else 1.3)
        d.t((x1 + x2) / 2, cy - 10, f"{pref}{j + 1}", 11, ec, MONO, "middle", 600)


# ── 5. 레인 라벨 및 셀 노드 ──────────────────────────────────────────────
for k, (lname, lsub, lcol, _, nodes) in enumerate(lanes):
    ly = lane_top(k)
    d.t(72, ly + 42, lname, 13, lcol, KR, "middle", 600)
    d.t(72, ly + 62, lsub, 12, MUTED, KR, "middle")
    ny = node_top(k)
    for j, (title, sub, ncol, is_focal) in enumerate(nodes):
        nx = step_x(j)
        cx = step_cx(j)
        if is_focal:
            d.tone(nx, ny, NODE_W, NODE_H, c=ACC, r=6, op="18", sw=1.5)
            tfg = ACC
        elif ncol:
            d.tone(nx, ny, NODE_W, NODE_H, c=ncol, r=6, op="10", sw=1.1)
            tfg = INK
        else:
            d.box(nx, ny, NODE_W, NODE_H, fill=PAPER2, stroke=RULE, sw=0.9, r=6)
            tfg = INK
        tfam = KR if any('가' <= ch <= '힣' for ch in title) else MONO
        sfam = KR if any('가' <= ch <= '힣' for ch in sub) else MONO
        tsize = 12 if tfam == KR else 11
        ssize = 12 if sfam == KR else 11
        d.t(cx, ny + 26, title, tsize, tfg, tfam, "middle", 600)
        d.t(cx, ny + 48, sub, ssize, MUTED, sfam, "middle")


# ── 6. 범례 ────────────────────────────────────────────────────────────
d.legend(444, [
    ("핵심 전환 (GC 스케줄링 정지)", ACC),
    ("A 대량 트리거", WARN),
    ("B 무거운 빌드", INFO),
    ("C Controller GC 병목", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "07-03.load-metrics-signals.svg")
d.save(out_path)
print("ok 07-03.load-metrics-signals.svg")
