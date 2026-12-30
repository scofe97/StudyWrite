#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Node/Pod 프로파일 수집(Alloy eBPF·scrape, 언어 SDK)에서 Pyroscope(v1)
Write/Compact/Read 경로와 Grafana UI(Diff Flamegraph · Tempo 스팬 ID 조회)까지의 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 620
LABEL_W = 88
STEP_W = 222
RIGHT_PAD = 24
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 52
Y_LANES = Y_START + HEADER_H  # 148
LANE_H = 140
NODE_W = 154
NODE_H = 96
NODE_PAD = (LANE_H - NODE_H) // 2  # 22
Y_END = Y_LANES + N_LANES * LANE_H  # 568
LEG_Y = Y_END  # 568 (단일 구분선으로 범례 분리)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


def legend_13(d, y, items):
    """표준 구분선 아래 13px 한글 범례 (폭 1000 에서 1.3% 기준 충족)."""
    d.line(12, y, d.w - 24, y, RULE, 0.8)
    d.t(12, y + 26, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 15}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 26, lab, 13, MUTED, KR, "start")
        kr_cnt = sum(1 for ch in lab if "가" <= ch <= "힣")
        asc_cnt = len(lab) - kr_cnt
        x += 22 + int(kr_cnt * 13.5 + asc_cnt * 7.8) + 34


d = D(
    W,
    H,
    "DATA FLOW · GRAFANA PYROSCOPE V1 PIPELINE",
    "Pyroscope(v1) 프로파일 수집·저장·연동 파이프라인",
    "Node/Pod의 Alloy(pyroscope.ebpf·pyroscope.scrape -> pyroscope.write)와 "
    "App SDK(HTTP /ingest · Push RPC)가 보낸 프로파일이 Pyroscope(v1) 쓰기 경로"
    "(Distributor·Ingester -> Object Storage, 외부 워커 Compactor 병합·인덱스 갱신)에 적재된 뒤 "
    "조회 경로(Query-Frontend·Query-Scheduler·Querier·Store-Gateway)가 프로파일을 반환해 "
    "Grafana UI(Diff Flamegraph · Tempo pyroscope.profile.id 조회)로 이어지는 흐름.",
    lead=None,
)
# 부제(lead) 13px 상향 (폭 1000 에서 1.3% 목표 충족, HEADER_Y_MAX=88 안쪽)
d.t(
    12,
    76,
    "Alloy·앱 SDK 프로파일이 Pyroscope(v1) 쓰기·압축·조회 경로를 거쳐 Grafana UI와 스팬 ID 조회로 이어집니다",
    13,
    MUTED,
    KR,
    "start",
)

# 1. 단계 헤더 (01..04, 02 INGEST 가 유일한 Focal)
steps = [
    ("01", "COLLECT", False),
    ("02", "INGEST", True),
    ("03", "STORE · READ", False),
    ("04", "COMPACT · UI", False),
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
    ("수집 계층", "NODE", INFO),
    ("쓰기 · 저장", "WRITE", ACC),
    ("조회 · 연동", "READ", WARN),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 4, ly + 56, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 78, name, 13, INK, KR, "middle", 600)

d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order: 노드 사각형보다 먼저, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

# 1 (Focal arrow): (0,0) 수집 -> (1,1) Distributor·Ingester
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], ACC, "acc", 1.6)
d.t(step_cx(1) - 44, lane_cy(0) - 14, "1 프로파일 전송", 13, ACC, KR, "middle", 600)

# 2a (블록 플러시): (1,1) -> (1,2) Object Storage
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], OK, "ok", 1.5)
mx2a = (x11 + w11 + x12) // 2
d.t(mx2a, lane_cy(1) - 14, "2a 플러시", 13, OK, KR, "middle", 600)

# 2b (외부 Compactor 압축·버킷 인덱스 갱신): (1,2) <-> (1,3)
mx2b = (x12 + w12 + x13) // 2
d.arrow([(x12 + w12, lane_cy(1) - 10), (x13, lane_cy(1) - 10)], OK, "ok", 1.4)
d.t(mx2b, lane_cy(1) - 22, "2b 압축", 13, OK, KR, "middle", 600)
d.arrow([(x13, lane_cy(1) + 12), (x12 + w12, lane_cy(1) + 12)], OK, "ok", 1.4)
d.t(mx2b, lane_cy(1) + 32, "인덱스", 13, OK, KR, "middle", 600)

# 3a (최근 샘플 조회): (1,1) 하단 -> (2,2) 좌측
d.arrow([(step_cx(1), y11 + h11), (step_cx(1), lane_cy(2)), (x22, lane_cy(2))], WARN, "warn", 1.5)
mx3a = (step_cx(1) + x22) // 2
d.t(mx3a, lane_cy(2) - 14, "3a 최근 샘플", 13, WARN, KR, "middle", 600)

# 3b (과거 블록 조회): (1,2) 하단 -> (2,2) 상단 (구분선 아래 여유 확보)
d.arrow([(step_cx(2), y12 + h12), (step_cx(2), y22)], OK, "ok", 1.5)
d.t(step_cx(2) + 14, y22 - 4, "3b 과거 블록", 13, OK, KR, "start", 600)

# 4 (프로파일 반환 -> Grafana UI): (2,2) -> (2,3)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], WARN, "warn", 1.5)
mx4 = (x22 + w22 + x23) // 2
d.t(mx4, lane_cy(2) - 28, "4 프로파일", 13, WARN, KR, "middle", 600)
d.t(mx4, lane_cy(2) - 10, "반환", 13, WARN, KR, "middle", 600)

# 4. 노드 정의 (빈 셀은 그리지 않음; Compactor 외부 워커 분리, Grafana UI 경계 정정)
nodes = [
    (0, 0, "시작: Node · Pod", "Alloy: ebpf · scrape", "→ pyroscope.write", "SDK: /ingest · Push", False, INFO),
    (1, 1, "Distributor·Ingester", "검증 · 해시 링 쿼럼", "메모리 버퍼링 · 병합", "write · /ingest · RPC", True, ACC),
    (1, 2, "Object Storage", "ULID 블록 (v1)", "meta · index.tsdb", "parquet · symdb", False, OK),
    (1, 3, "Compactor", "수직 · 수평 압축", "소프트 · 하드 삭제", "버킷 인덱스 갱신", False, OK),
    (2, 2, "Querier·Store-Gateway", "Query-Frontend", "Query-Scheduler", "Ingester + 블록 병합", False, WARN),
    (2, 3, "Grafana UI", "Diff Flamegraph", "Tempo 스팬 ID 조회", "pyroscope.profile.id", False, WARN),
]

for k, j, title, l1, l2, l3, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = col if col in (WARN, OK) else INK

    t_sz = 13 if has_kr(title) else 11
    d.t(cx, y + 22, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)
    for idx, line_txt in enumerate((l1, l2, l3)):
        ly = y + 44 + idx * 19
        is_kr = has_kr(line_txt)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ly, line_txt, 13 if is_kr else 11, lc, KR if is_kr else MONO, "middle")

legend_13(
    d,
    LEG_Y,
    [
        ("Node · Pod 수집", INFO),
        ("수신 · 버퍼링(Focal)", ACC),
        ("블록 저장 · 압축", OK),
        ("조회 · UI 연동", WARN),
    ],
)

out = ASSETS / "02-04.pyroscope-pipeline.svg"
d.save(str(out))
print("wrote", out.name)
