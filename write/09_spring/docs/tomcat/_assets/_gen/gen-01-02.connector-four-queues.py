#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Apache Tomcat 10.1.63 AbstractEndpoint·Acceptor·NioEndpoint·LimitLatch·TaskQueue + Spring Boot 3.5.0 ServerProperties + Linux ip-sysctl·listen(2)
# 타입 스펙: type-data-flow
"""Tomcat NIO 커넥터 네 관문(accept 큐 · LimitLatch · Poller/TaskQueue · 워커 풀)과 포화 시 앞단 관측 흐름."""
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 980
LABEL_W = 96
STEP_W = 216
RIGHT_PAD = 20
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 104
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 144
LANE_H = 128
NODE_W = 156
NODE_H = 80
NODE_PAD = 24
Y_END = Y_LANES + N_LANES * LANE_H  # 528
LEG_Y = 552
H = 600
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


def draw_legend(d, y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 92
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(sum(14.5 if "가" <= ch <= "힣" else 8.2 for ch in lab))
    assert x <= d.w - 16, f"legend overflow: {x} > {d.w - 16}"


d = D(
    W,
    H,
    "DATA FLOW · TOMCAT NIO FOUR GATES",
    "Tomcat NIO 커넥터 네 관문과 상한 포화 분기",
    "앞단 프록시 요청이 커널 accept 큐(min(acceptCount 100, somaxconn 4096)), Tomcat Acceptor와 LimitLatch(maxConnections=8192), NIO Poller와 TaskQueue, 작업 스레드 풀(maxThreads=200)을 차례로 통과하는 흐름과 LimitLatch 역압 피드백 및 포화 시 앞단 504·502 분기",
    lead=None,
)
# 한 줄 요약 13px (폭 980 대비 1.3% 이상 확보, dd.py 무수정)
d.t(
    12,
    76,
    "요청은 네 관문을 지나며, LimitLatch 역압은 커널 큐로 돌아가고 포화 위치에 따라 504·502가 갈린다",
    13,
    MUTED,
    KR,
    "start",
)

# 1. 단계 헤더 (01..04, 04 WORKER 가 유일한 Focal)
steps = [
    ("01", "KERNEL QUEUE", False),
    ("02", "LIMIT LATCH", False),
    ("03", "POLLER · QUEUE", False),
    ("04", "WORKER POOL", True),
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
    ("OS 커널", "KERNEL", INFO),
    ("Tomcat NIO", "TOMCAT", ACC),
    ("앞단 관측", "PROXY", BAD),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 50, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 72, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x20, y20, w20, h20 = node_rect(2, 0)
x22, y22, w22, h22 = node_rect(2, 2)

# 흐름 1: 커널 accept 큐 (0,0) -> Tomcat Acceptor·LimitLatch (1,1)
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], INFO, "info", 1.5)
d.t(step_cx(1) - 10, lane_cy(0) - 10, "1 accept()", 11, INFO, MONO, "end", 600)

# 흐름 2: Acceptor·LimitLatch (1,1) -> Poller·TaskQueue (1,2) (간격 60px)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], OK, "ok", 1.5)
d.t((x11 + w11 + x12) // 2, lane_cy(1) - 10, "2 등록", 13, OK, KR, "middle", 600)

# 흐름 3: Poller·TaskQueue (1,2) -> 작업 스레드 풀 (1,3) (Focal 색은 04 박스에 한정)
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], OK, "ok", 1.5)
d.t((x12 + w12 + x13) // 2, lane_cy(1) - 10, "3 제출", 13, OK, KR, "middle", 600)

# 포화 분기 1a: 커널 accept 큐 (0,0) -> 앞단 관측 (2,0) (왼쪽 세로선)
x_1a = step_cx(0) - 40
d.arrow([(x_1a, y00 + h00), (x_1a, y20)], BAD, "bad", 1.4, "5 4")
d.t(x_1a - 10, lane_cy(1) + 4, "1a 초과", 13, BAD, KR, "end", 600)

# 내부 역압 2a: LimitLatch (1,1) -> 커널 accept 큐 (0,0) (역압 피드백, PROXY 레인 밖)
x_2a = step_cx(0) + 20
y_2a = y11 + 28
d.arrow([(x11, y_2a), (x_2a, y_2a), (x_2a, y00 + h00)], WARN, "warn", 1.4, "5 4")
d.t(x_2a + 10, y_2a - 12, "2a 8192 역압", 13, WARN, KR, "start", 600)

# 포화 분기 3a: 작업 스레드 풀 (1,3) 200/200 포화 -> resp header 504 (2,2)
d.arrow([(step_cx(3), y13 + h13), (step_cx(3), lane_cy(2)), (x22 + w22, lane_cy(2))], BAD, "bad", 1.4, "5 4")
d.t(step_cx(3) - 12, lane_cy(2) - 12, "3a 200/200 포화", 13, BAD, KR, "end", 600)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: OS 커널
    (0, 0, "시작: accept 큐", "min(acceptCount 100,", "somaxconn 4096)", False, INFO),
    # Lane 1: Tomcat NIO
    (1, 1, "Acceptor·LimitLatch", "maxConnections=8192", "keep-alive 포함", False, OK),
    (1, 2, "Poller·TaskQueue", "OPEN_READ→execute()", "2^31-1(무제한급)", False, OK),
    (1, 3, "작업 스레드 풀", "maxThreads=200", "minSpareThreads=10", True, ACC),
    # Lane 2: 앞단 프록시 관측 (2,1 비움: LimitLatch는 직접 오류 없이 2a 역압)
    (2, 0, "504 · RST 502", "SYN 드롭 → 504", "ACK: 0 무시·1 RST", False, BAD),
    (2, 2, "resp header 504", "TaskQueue 대기 적체", "read_timeout 만료", False, BAD),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    t_sz = 13 if has_kr(title) else 11
    d.t(cx, y + 23, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 46, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 67, l2, s2_sz, MUTED, KR if has_kr(l2) else MONO, "middle")

draw_legend(
    d,
    LEG_Y,
    [
        ("커널 수신", INFO),
        ("정상 전달", OK),
        ("포화 대상(Focal)", ACC),
        ("내부 역압", WARN),
        ("504·502 실패", BAD),
    ],
)

out = ASSETS / "01-02.connector-four-queues.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
