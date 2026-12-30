#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""감사 로그·워크로드 상태·호스트 통신 기록에서 침해 흔적을 필터링해 단일 타임라인으로 병합하는 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (3레인 × 4단계, W=960, 4px 그리드)
W = 960
LABEL_W = 104
STEP_W = 208
RIGHT_PAD = 24
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

TRIGGER_Y = 92
HEADER_Y = 136
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 188
LANE_H = 104
NODE_W = 160
NODE_H = 72
LANE_Y_END = LANE_Y0 + N_LANES * LANE_H  # 500
LEGEND_Y = LANE_Y_END + 24  # 524
H = LEGEND_Y + 48  # 572
assert W % 4 == 0 and H % 4 == 0 and H - (LEGEND_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return LANE_Y0 + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    x = step_cx(j) - NODE_W // 2
    y = LANE_Y0 + k * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · K8S THREAT HUNTING CORRELATION",
    "감사·워크로드·호스트 침해 흔적 교차 헌팅 흐름",
    "AuditEvent JSON, Pod status.containerStatuses, 노드 auth.log 와 conntrack 세 원천에서 "
    "실제 필드 필터(resource=secrets, token·403→200, imageID=@sha256:, ss·conntrack·SSH·DNS)를 거쳐 "
    "권한 영속화·자격증명 탈취·변조 파드·C2 호스트 접속 징후를 추출하고 UTC·IP 교차 기준 단일 침해 타임라인으로 병합하는 흐름이다.",
    lead=None,
)
d.t(12, 74, "세 원천 로그와 파드 상태에서 핵심 필드를 추출해 단일 UTC 침해 타임라인으로 합칩니다", 13, MUTED, KR, "start")

# 시작 요청 트리거 배지 (col 0 상단, 01 단계 헤더로 직결)
c0x = step_cx(0)
d.box(c0x - 80, TRIGGER_Y, 160, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(c0x, TRIGGER_Y + 17, "시작: 침해 의심 시점", 13, INFO, KR, "middle", 600)
d.arrow([(c0x, TRIGGER_Y + 24), (c0x, HEADER_Y)], INFO, "info", 1.4)

STEPS = [
    ("01", "SOURCE", False),
    ("02", "FILTER", False),
    ("03", "DETECT", False),
    ("04", "TIMELINE", True),
]

LANES = [
    ("AUDIT", "API 감사"),
    ("POD", "파드 상태"),
    ("HOST", "노드 통신"),
]

# 레인 배경·구분선·라벨 (레인 코드는 단계 상태색과 혼용하지 않고 MUTED 고정)
for k, (code, name) in enumerate(LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" '
            f'height="{LANE_H}" fill="{INK}05"/>'
        )
    d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    cy = ly + LANE_H // 2
    d.t(LABEL_W // 2 + 6, cy - 6, code, 11, MUTED, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 6, cy + 14, name, 13, INK, KR, "middle", 600)

d.line(12, LANE_Y_END, W - RIGHT_PAD, LANE_Y_END, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y_END, RULE, 0.8)

# 단계 헤더 (04 TIMELINE 이 유일한 Focal)
for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}24" if focal else PAPER2
    stroke = ACC if focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 38, lab, 12, c, MONO, "middle", 600 if focal else 400)

# 화살표 (z-order: 노드보다 먼저 그림, 직각 경로 전용, 교차 0)
for k, tag in enumerate(("a", "b", "c")):
    x0, y0, w0, h0 = node_rect(k, 0)
    x1, y1, w1, h1 = node_rect(k, 1)
    x2, y2, w2, h2 = node_rect(k, 2)
    cy = lane_cy(k)
    d.arrow([(x0 + w0, cy), (x1 - 2, cy)], INFO, "info", 1.4)
    d.t((x0 + w0 + x1) // 2, cy - 10, f"1{tag}", 11, INFO, MONO, "middle", 600)
    d.arrow([(x1 + w1, cy), (x2 - 2, cy)], WARN, "warn", 1.4)
    d.t((x1 + w1 + x2) // 2, cy - 10, f"2{tag}", 11, WARN, MONO, "middle", 600)

# Col 2 -> Focal Col 3 (1,3) 병합
x02, y02, w02, h02 = node_rect(0, 2)
x12, y12, w12, h12 = node_rect(1, 2)
x22, y22, w22, h22 = node_rect(2, 2)
x13, y13, w13, h13 = node_rect(1, 3)
cx3 = step_cx(3)

d.arrow([(x02 + w02, lane_cy(0)), (cx3, lane_cy(0)), (cx3, y13 - 2)], BAD, "bad", 1.4)
d.t((x02 + w02 + cx3) // 2, lane_cy(0) - 10, "3a", 11, BAD, MONO, "middle", 600)

d.arrow([(x12 + w12, lane_cy(1)), (x13 - 2, lane_cy(1))], BAD, "bad", 1.4)
d.t((x12 + w12 + x13) // 2, lane_cy(1) - 10, "3b", 11, BAD, MONO, "middle", 600)

d.arrow([(x22 + w22, lane_cy(2)), (cx3, lane_cy(2)), (cx3, y13 + h13 + 2)], BAD, "bad", 1.4)
d.t((x22 + w22 + cx3) // 2, lane_cy(2) - 10, "3c", 11, BAD, MONO, "middle", 600)

# 노드 정의 (빈 셀 (0,3)·(2,3) 은 그리지 않음)
NODES = [
    # Col 0: 원천
    (0, 0, "AuditEvent", ("sourceIPs · status", "objectRef · verb"), "info"),
    (1, 0, "Pod status", ("containerStatuses", "ownerReferences"), "info"),
    (2, 0, "호스트 기록", ("auth.log · ss", "conntrack · DNS"), "info"),
    # Col 1: 실제 필드 필터 (원천별 분리: API 403→200 은 AUDIT 레인에 배치)
    (0, 1, "jq · LogQL", ("resource=secrets", "token · 403→200"), "warn"),
    (1, 1, "스펙 · 이미지", ("imageID=@sha256:", "privileged=true"), "warn"),
    (2, 1, "소켓 · SSH 추출", ("ss · conntrack", "SSH · DNS 질의"), "warn"),
    # Col 2: 탐지된 침해 징후
    (0, 2, "계정 · Secret", ("CSR · SA토큰", "대량 list · exec"), "bad"),
    (1, 2, "변조 · 단독 파드", ("digest 불일치", "컨트롤러 부재"), "bad"),
    (2, 2, "C2 · 호스트 접속", ("외부 소켓 · DNS", "SSH 로그인 이력"), "bad"),
    # Col 3: Focal 단일 병합 타임라인 (sourceIPs ↔ 호스트 IP/SSH 교차 지점)
    (1, 3, "침해 타임라인", ("UTC · IP 교차 정렬", "격리 대상 확정"), "focal"),
]

STATE_STYLE = {
    "info": (INFO, "12", 1.0, INK),
    "warn": (WARN, "12", 1.0, INK),
    "bad": (BAD, "14", 1.1, BAD),
    "focal": (ACC, "18", 1.6, ACC),
}

for k, j, title, lines, st in NODES:
    nx, ny, nw, nh = node_rect(k, j)
    cx = nx + nw // 2
    col, op, sw, t_col = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    d.t(cx, ny + 22, title, 13 if ft == KR else 12, t_col, ft, "middle", 600)

    ys = (ny + 42, ny + 60)
    for txt, ty in zip(lines, ys):
        fam = KR if has_kr(txt) else MONO
        sz = 13 if fam == KR else 11
        fill = INK if st == "focal" else MUTED
        d.t(cx, ty, txt, sz, fill, fam, "middle", 400)

# 범례 (한글 13px, 아래 여유 24px)
d.line(12, LEGEND_Y, W - RIGHT_PAD, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 24, "LEGEND", 8, SOFT, MONO, "start")
lx = 88
for lab, c in (
    ("원천 로그·상태", INFO),
    ("필드 추출·대조", WARN),
    ("침해 징후", BAD),
    ("타임라인 병합(핵심)", ACC),
):
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 13}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 24, lab, 13, MUTED, KR, "start")
    lx += 48 + sum(13 if has_kr(ch) else 8 for ch in lab)

out = ASSETS / "05-03.audit-runtime-hunting-flow.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
