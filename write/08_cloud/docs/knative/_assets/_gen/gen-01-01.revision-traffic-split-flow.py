#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 레인 셋(기본 URL · Route/네트워크 · 태그 URL) × 단계 넷(요청 진입 · Route 분기 · 불변 Revision · 즉시 롤백)
"""외부 요청이 Knative 네트워킹 계층과 Route 규칙을 거쳐 불변 Revision으로 분기(기본 90/10, 태그 100% 직결)되고 장애 시 운영자·CD가 가중치만 100:0으로 패치하는 흐름.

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

W, H = 1000, 608
LABEL_W = 88
STEP_W = 224
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 132
NODE_W = 188
NODE_H = 88
NODE_PAD = (LANE_H - NODE_H) // 2  # 22
Y_END = Y_LANES + N_LANES * LANE_H  # 532
LEG_Y = 556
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
    "DATA FLOW · KNATIVE ROUTE TRAFFIC SPLIT AND ROLLBACK",
    "Route 가중치·태그 분기와 무재빌드 즉시 롤백 흐름",
    "기본 호스트(order.default.example.com, 1a)와 태그 호스트(canary-order.default.example.com, 옵션 플래그 활성 시 "
    "Knative-Serving-Tag 헤더, 1b) 요청이 Knative 네트워킹 계층(Kourier 또는 Istio)의 Route 규칙에 닿는다. "
    "Route는 기본 요청을 order-00001에 90%(2a), order-00002에 10%(2b) 분배하고 태그 요청은 비율과 무관하게 order-00002로 100% 직결한다(2c). "
    "운영자나 외부 모니터링·CD가 order-00002 오류를 감지하면(3) 자동 롤백 없이 제어면에서 ksvc spec.traffic만 100:0으로 패치해 "
    "규칙을 반영함으로써 기본 트래픽을 order-00001로 100% 즉시 복귀시키고(4a) order-00002는 운영 유입 0%로 격리한다(4b).",
    lead="기본 요청은 90/10으로, 태그 요청은 100% 직결되며 장애 복구는 ksvc의 spec.traffic 패치만으로 끝납니다",
)

# 1. 단계 헤더 (01..04, 02 ROUTE 가 유일한 강조 열)
steps = [
    ("01", "INGRESS", False),
    ("02", "ROUTE", True),
    ("03", "REVISION", False),
    ("04", "ROLLBACK (POST)", False),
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

# 2. 레인 배경 및 구분선 (x1=16 사용 — dd-lint 범례 구분선 오탐 회피)
lanes = [
    ("기본 URL", "MAIN", INFO),
    ("네트워크", "ROUTE", ACC),
    ("태그 URL", "TAG", WARN),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 54, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 76, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 배치 (z-order 준수, 직각 단일 꺾임, 교차 0)
x00, y00, w00, h00 = node_rect(0, 0)
x20, y20, w20, h20 = node_rect(2, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x02, y02, w02, h02 = node_rect(0, 2)
x22, y22, w22, h22 = node_rect(2, 2)
x03, y03, w03, h03 = node_rect(0, 3)
x13, y13, w13, h13 = node_rect(1, 3)
x23, y23, w23, h23 = node_rect(2, 3)

# 1a: 기본 URL -> Route · KIngress 상단
cx1 = step_cx(1)  # 424
d.arrow([(x00 + w00, lane_cy(0)), (cx1, lane_cy(0)), (cx1, y11)], INFO, "info", 1.5)
d.t((x00 + w00 + cx1) // 2, lane_cy(0) - 14, "1a Host 기본", 13, INFO, KR, "middle", 600)

# 1b: 태그 URL -> Route · KIngress 하단 좌측 (호스트명 기본, 헤더는 옵션)
x_tag_in = cx1 - 40  # 384
d.arrow([(x20 + w20, lane_cy(2)), (x_tag_in, lane_cy(2)), (x_tag_in, y11 + h11)], WARN, "warn", 1.5)
d.t((x20 + w20 + x_tag_in) // 2, lane_cy(2) - 14, "1b 태그 Host", 13, WARN, KR, "middle", 600)
d.t((x20 + w20 + x_tag_in) // 2, lane_cy(2) + 20, "(헤더 옵션)", 13, MUTED, KR, "middle")

# 2a: Route -> order-00001 (기본 90%)
cor12 = x11 + w11 + 18  # 536
d.arrow([(x11 + w11, lane_cy(1) - 16), (cor12, lane_cy(1) - 16), (cor12, lane_cy(0)), (x02, lane_cy(0))], OK, "ok", 1.5)
d.t(cor12 - 8, lane_cy(0) - 14, "2a 기본 90%", 13, OK, KR, "end", 600)

# 2b: Route -> order-00002 상단 진입 (기본 10%, 유일 focal 화살표 ACC)
y_v2_main = lane_cy(2) - 20  # 446
d.arrow([(x11 + w11, lane_cy(1) + 16), (cor12, lane_cy(1) + 16), (cor12, y_v2_main), (x22, y_v2_main)], ACC, "acc", 1.8)
d.t(cor12 - 10, y_v2_main - 14, "2b 기본 10%", 13, ACC, KR, "end", 600)

# 2c: Route 하단 우측 -> order-00002 하단 진입 (태그 요청 100% 직결, 기본 비율과 분리)
x_tag_out = cx1 + 12  # 436
y_v2_tag = lane_cy(2) + 22  # 488
d.arrow([(x_tag_out, y11 + h11), (x_tag_out, y_v2_tag), (x22, y_v2_tag)], WARN, "warn", 1.6)
d.t((x_tag_out + x22) // 2, y_v2_tag + 20, "2c 태그 100% 직결", 13, WARN, KR, "middle", 600)

# 3: 운영자·CD 오류 감지 -> 제어면 ksvc spec.traffic 패치 (점선)
cor23 = x22 + w22 + 18  # 760
d.arrow([(x22 + w22, lane_cy(2)), (cor23, lane_cy(2)), (cor23, lane_cy(1)), (x13, lane_cy(1))], BAD, "bad", 1.5, "5 4")
d.t(cor23 - 8, lane_cy(1) - 14, "3 운영자·CD 감지", 13, BAD, KR, "end", 600)

# 4a: 제어면 규칙 반영 -> order-00001 기본 100% 복귀 (점선으로 제어면 갱신 구분)
cx3 = step_cx(3)
d.arrow([(cx3, y13), (cx3, y03 + h03)], OK, "ok", 1.6, "5 3")
d.t(cx3 - 10, y03 + h03 + 16, "4a 규칙 100%", 13, OK, KR, "end", 600)

# 4b: 제어면 규칙 반영 -> order-00002 기본 0% 격리 (점선으로 제어면 갱신 구분)
d.arrow([(cx3, y13 + h13), (cx3, y23)], BAD, "bad", 1.5, "5 3")
d.t(cx3 - 10, y23 - 5, "4b 규칙 0%", 13, BAD, KR, "end", 600)

# 기존 v1 스냅샷 유지(무재빌드) 연속선
d.arrow([(x02 + w02, lane_cy(0)), (x03, lane_cy(0))], MUTED, "ar", 1.2, "4 4")
d.t((x02 + w02 + x03) // 2, lane_cy(0) - 14, "유지", 13, MUTED, KR, "middle")

# 4. 노드 렌더 (lane, step, title, l1, l2, focal, style_col)
# style_col == "ctrl" 은 제어면 패치 동작을 데이터 플레인 워크로드(WARN)와 시각 분리
nodes = [
    # Step 0: 요청 진입
    (0, 0, "시작: 기본 요청", "order.default.example.com", "운영 트래픽 진입", False, INFO),
    (2, 0, "시작: 태그 요청", "canary-order.default.example.com", "전용 URL 스모크", False, WARN),
    # Step 1: 유일 Focal 노드 (Route · KIngress)
    (1, 1, "Route · KIngress", "Kourier · Istio", "가중치·Host·Tag 분기", True, ACC),
    # Step 2: 불변 Revision
    (0, 2, "order-00001 (v1)", "기본 90% 수신", "order@sha256:a1..", False, OK),
    (2, 2, "order-00002 (v2)", "기본 10% · 태그 100%", "order@sha256:9f..", False, WARN),
    # Step 3: 장애 후 즉시 롤백
    (0, 3, "order-00001 복귀", "기본 100% 수신", "새 Revision·재빌드 없음", False, OK),
    (1, 3, "ksvc 제어면 패치", "spec.traffic 100:0", "수동·CD (자동 롤백 없음)", False, "ctrl"),
    (2, 3, "order-00002 격리", "운영 유입 0% 차단", "tag URL 디버깅 유지", False, BAD),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == "ctrl":
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 3"/>'
        )
        t_col = INK
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.1)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 23, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    sz1 = 13 if has_kr(l1) else (9 if len(l1) >= 28 else (10 if len(l1) >= 22 else 11))
    sz2 = 13 if has_kr(l2) else (10 if len(l2) >= 22 else 11)
    d.t(cx, y + 48, l1, sz1, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 72, l2, sz2, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("기본 진입", INFO),
        ("Route 분기 (핵심)", ACC),
        ("안정 v1·즉시 복귀", OK),
        ("태그·카나리 v2", WARN),
        ("장애 감지·격리", BAD),
    ],
)

out = ASSETS / "01-01.revision-traffic-split-flow.svg"
d.save(str(out))
print(f"wrote {out}")
